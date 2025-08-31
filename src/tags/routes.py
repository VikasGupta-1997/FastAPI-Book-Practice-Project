from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from .schema import CreateTag
from src.db.main import get_session
from src.config.protect_route import require_role
from .service import TagServices
from .schema import ReadTag

tag_router = APIRouter()
tag_service = TagServices()

@tag_router.get('/health-check')
async def check():
    return "hello"

@tag_router.post('/')
async def create_tag(tag_data: CreateTag, session: AsyncSession = Depends(get_session), _: dict = Depends(require_role(["user"]))):
    tag = await tag_service.create_tag(tag_data, session)
    return tag

@tag_router.get('/', response_model=list[ReadTag])
async def get_all_tags(session: AsyncSession = Depends(get_session), _: dict = Depends(require_role(["user"]))):
    tags = await tag_service.get_all_tags(session)
    return tags