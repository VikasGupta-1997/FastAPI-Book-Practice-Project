from fastapi import APIRouter, Depends, status, BackgroundTasks, UploadFile, File, Request, HTTPException
from fastapi.responses import JSONResponse
from sqlmodel.ext.asyncio.session import AsyncSession
from .services import UserServices
from src.errors.base import DuplicateResource, ServerError
from .schemas import CreateUser, ReadUser, LoginUser, ImageOut
from src.db.main import get_session
from fastapi.encoders import jsonable_encoder
from src.utils.api_response import APIResponse, FlexibleAPIResponse
from src.utils.token import create_verification_token

import os

auth_router = APIRouter()
user_services = UserServices()
MEDIA_URL = "/media"

@auth_router.get('/health-check')
async def check_health():
    return { "message": "hello" }

@auth_router.get('/verify-user', status_code=200)
async def verify_user(token: str, session: AsyncSession = Depends(get_session)):
    verified_status = await user_services.verify_user(token, session)
    return { "verified_status": verified_status}

@auth_router.post('/create-user',  response_model=APIResponse[ReadUser], status_code=201)
# @auth_router.post('/create-user',  response_model=FlexibleAPIResponse, status_code=201)
async def create_user(user_data: CreateUser, bg: BackgroundTasks, session: AsyncSession = Depends(get_session)):
    exists = await user_services.user_exisits(user_data.email, session)
    if exists:
        raise DuplicateResource("User with this email or username already exists")
    new_user = await user_services.create_user(user_data, session)
    response_data = ReadUser.model_validate(new_user, from_attributes=True)
    token=create_verification_token(str(response_data.uid))
    bg.add_task(user_services.send_verification_mail, response_data.email, token)
    # This is the best way as it auto docs itself so clean to understand for other devs
    return APIResponse(
        message="User created successfully! Please check your email to verify.",
        data=response_data
    )
    # One way to send JSON resposne
    # return JSONResponse(
    #     content={
    #         "message": "User created successfully",
    #         "data": jsonable_encoder(response_data)
    #     },
    #     status_code=status.HTTP_201_CREATED
    # )
    # second way to send more flexible json data
    # return FlexibleAPIResponse(
    #     message="User created successfully !",
    #     data={
    #         "created_user": ReadUser.model_validate(new_user, from_attributes=True),
    #     }
    # )
    
@auth_router.post('/login', response_model=APIResponse[dict], status_code=status.HTTP_200_OK)
async def login(login_data: LoginUser, session: AsyncSession = Depends(get_session)):
    login_resp = await user_services.login(login_data, session)
    return APIResponse(
        message="User login succesfully !",
        data=login_resp
    )
    
@auth_router.get('/refresh', response_model=APIResponse[dict])
async def refresh_token(refresh_token: str, session: AsyncSession = Depends(get_session)):
    rt = await user_services.update_token(refresh_token, session)
    return APIResponse(message="Token refreshed", data=rt)

@auth_router.get('/logout', response_model=APIResponse[dict])
async def logout(refresh_token: str, session: AsyncSession = Depends(get_session)):
    await user_services.logout(refresh_token, session)
    return APIResponse(message="Logged out successfully", data={})

@auth_router.post("/user/{user_id}/upload-profile", response_model=APIResponse[dict])
async def upload_profile(
    user_id: str,
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
):
    try:
        file_path = await user_services.upload_profile_image(user_id, file, session)
        return APIResponse(
            message="Profile image uploaded successfully",
            data={"file_path": file_path},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
@auth_router.delete("/user/{user_id}/delete-profile", response_model=APIResponse[dict])
async def delete_profile(
    user_id: str,
    session: AsyncSession = Depends(get_session),
):
    try:
        await user_services.delete_profile_image(user_id, session)
        return APIResponse(
            message="Profile image deleted successfully",
            data={}
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    