from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from src.config.settings import Config

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")  
# 👆 Just a hint for docs — your actual login endpoint already exists

def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Dependency to validate JWT from Authorization header.
    Returns user data from token payload if valid.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=[Config.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception

        # You can also fetch user from DB if needed
        return {
            "uid": user_id,
            "email": payload.get("email"),
            "role": payload.get("role"),
            "is_verified": payload.get("is_verified"),
        }
    except JWTError:
        raise credentials_exception
    

def require_role(allowed_roles: list[str]):
    """
    Dependency to enforce RBAC.
    - allowed_roles: list of roles allowed on this route
    """
    def role_checker(current_user: dict = Depends(get_current_user)):
        roles = current_user.get("role")

        # normalize roles to always be a list
        if isinstance(roles, str):
            roles = [roles]

        # ✅ JS-like includes check
        if not any(role in allowed_roles for role in roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )
        return current_user

    return role_checker
