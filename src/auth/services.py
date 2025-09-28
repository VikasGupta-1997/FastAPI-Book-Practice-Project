from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException, UploadFile
from src.auth.model import User, RefreshToken
from src.auth.schemas import CreateUser, LoginUser
from sqlalchemy import select
from jose import JWTError
from pathlib import Path
import mimetypes
from .model import User
from src.utils.hash_password import hash_password, verify_password
from src.utils.token import decode_verification_token, create_verification_token, create_refresh_token
from sqlalchemy.exc import SQLAlchemyError
from src.errors.base import DatabaseError, ResourceNotFound, InvalidCredentials, DuplicateResource
from src.config.settings import Config
from src.utils.send_email import EmailService
from src.utils import get_base_url
import logging
from datetime import datetime
import aiofiles
import aiofiles.os
from uuid import uuid4
from typing import Optional

logger = logging.getLogger(__name__)

PROFILE_SUBDIR = "profile_images"
MEDIA_ROOT = Path("uploads").resolve()
PROFILE_DIR = MEDIA_ROOT / PROFILE_SUBDIR
PROFILE_DIR.mkdir(parents=True, exist_ok=True)



class UserServices:
    
    @staticmethod
    def _pick_extension(content_type: str, original_name: str) -> str:
        # Prefer MIME → extension; fallback to original suffix
        ext = mimetypes.guess_extension(content_type) or Path(original_name).suffix
        # Normalize jpeg -> .jpg
        if ext == ".jpeg":
            ext = ".jpg"
        if ext.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            # Default safe extension for allowed images if MIME gave us something odd
            ext = ".jpg"
        return ext.lower()
    
    async def user_exisits(self, email: str, session: AsyncSession):
        user_exists_statement = select(User).where(
            User.email == email
        )
        result = await session.exec(user_exists_statement)
        return result.scalars().first()
    
    async def send_verification_mail(self, email: str, token: str):
        base_url = get_base_url() 
        link = f"{base_url}/api/v1/auth/verify-user?token={token}"
        subject = "Verify your account"
        body = f"""
        <p>Click the link below to verify your account:</p>
        <a href="{link}">Verify Account</a>
        <p>This link will expire in {Config.VERIFY_EXP_MINUTES} minutes.</p>
        """
        email_service = EmailService()
        try:
            await email_service.send_email(
                recipients=[email],
                subject=subject,
                body=body,
                subtype="html"
            )
        except Exception as e:
            # Don’t block user creation on email failure
            logger.error(f"Failed to send verification email to {email}: {str(e)}")
    
    async def verify_user(self, token: str, session: AsyncSession):
        try:
            user_id = decode_verification_token(token)
            if not user_id:
                raise HTTPException(status_code=400, detail="Invalid or expired token")

            # Fetch user
            statement = select(User).where(User.uid == user_id)
            result = await session.exec(statement)
            user = result.scalars().first() 
            if not user:
                raise ResourceNotFound()

            # Update is_verified
            if user.is_verified:
                return {"message": "User already verified", "data": {"uid": str(user.uid)}}

            user.is_verified = True
            session.add(user)
            await session.commit()
            await session.refresh(user)

            return {"message": "User verified successfully!", "data": {"uid": str(user.uid)}}

        except JWTError:
            raise HTTPException(status_code=400, detail="Invalid or expired token")

    
    async def create_user(self, user_data: CreateUser, session: AsyncSession):
        try:
            user_data_dict = user_data.model_dump()

            # Hash password
            raw_password = user_data_dict.pop("password")
            password_hash = hash_password(raw_password)

            # Create new user
            new_user = User(**user_data_dict, password_hash=password_hash)
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)

            return new_user

        except SQLAlchemyError as e:
            await session.rollback()
            raise DatabaseError(str(e))  # custom error class
    
    async def login(self, login_data: LoginUser, session: AsyncSession):
        try:
            user_exists = await self.user_exisits(login_data.email, session)
            if not user_exists:
                raise ResourceNotFound("No User found!")
            if not verify_password(login_data.password, user_exists.password_hash):
                raise InvalidCredentials("Invalid credentials")
            
            access_token = create_verification_token(
                str(user_exists.uid), 
                { 
                    "email": user_exists.email, 
                    "is_verified": user_exists.is_verified,
                    "role": user_exists.role
                },
                Config.VERIFY_EXP_MINUTES
            )
            refresh_token = create_refresh_token()
            # Store refresh token in DB
            db_token = RefreshToken(user_id=str(user_exists.uid), token=refresh_token)
            session.add(db_token)
            await session.commit()
            await session.refresh(db_token)
            return {
                "user": {
                    "uid": str(user_exists.uid),
                    "username": user_exists.username,
                    "email": user_exists.email,
                    "role": user_exists.role
                },
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer"
            }
        except SQLAlchemyError as e:
            await session.rollback()
            raise InvalidCredentials("Invalid credentials")
        
    async def update_token(self, refresh_token: str, session: AsyncSession):
        query = await session.exec(select(RefreshToken).where(RefreshToken.token == refresh_token))
        db_token = query.scalars().first()

        if not db_token or db_token.revoked or db_token.expires_at < datetime.utcnow():
            raise InvalidCredentials("Invalid or expired refresh token")

        # ✅ get user details (so we can include email/role/etc in JWT)
        user = await session.get(User, db_token.user_id)
        if not user:
            raise InvalidCredentials("User not found")
        # ✅ Issue new access token (using same helper as /login)
        access_token = create_verification_token(
            str(user.uid),
            {
                "email": user.email,
                "is_verified": user.is_verified,
                "role": user.role,
            },
            Config.VERIFY_EXP_MINUTES
        )

        return {"access_token": access_token, "refresh_token": refresh_token}
    
    async def logout(self, refresh_token, session: AsyncSession):
        query = await session.exec(select(RefreshToken).where(RefreshToken.token == refresh_token))
        db_token = query.scalars().first()
        if db_token:
            db_token.revoked = True
            db_token.revoked_at = datetime.utcnow()
            await session.commit()
        else:
            raise InvalidCredentials("Wrong token passed !")
        
    async def upload_profile_image(
        self, user_id: str, file: UploadFile, session: AsyncSession
    ) -> str:

        # 1. Validate user
        user = await session.get(User, user_id)
        if not user:
            raise ResourceNotFound("User not found")

        # 2. Validate file type
        ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
        if file.content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        # 3. Generate safe file name
        ext = self._pick_extension(file.content_type, file.filename)
        filename = f"{uuid4().hex}{ext}"
        dest = PROFILE_DIR / filename
        MAX_BYTES = 5 * 1024 * 1024  # 5 MB
        
        # 4. Save file with aiofiles
        try:
            content = await file.read()
            if len(content) > MAX_BYTES:
                raise HTTPException(status_code=400, detail="File too large")

            async with aiofiles.open(dest, "wb") as out_file:
                await out_file.write(content)
        finally:
            await file.close()

        # 5. Update user record (store relative path)
        user.profile_image = str(Path("uploads") / PROFILE_SUBDIR / filename)
        session.add(user)
        await session.commit()
        await session.refresh(user)

        return user.profile_image
    

    async def delete_profile_image(self, user_id: str, session: AsyncSession) -> None:
        """
        Deletes user's profile image from disk and clears DB field.
        """

        # 1. Validate user
        user = await session.get(User, user_id)
        if not user:
            raise ResourceNotFound("User not found")

        # 2. Check if profile image exists
        if not user.profile_image:
            raise HTTPException(status_code=404, detail="No profile image to delete")

        file_path = Path(user.profile_image)  # stored relative path
        abs_path = Path.cwd() / file_path

        # 3. Delete from disk
        try:
            if abs_path.exists():
                await aiofiles.os.remove(abs_path)
        except Exception as e:
            logger.warning(f"Failed to remove file {abs_path}: {e}")

        # 4. Update DB
        user.profile_image = None
        session.add(user)
        await session.commit()
        await session.refresh(user)

