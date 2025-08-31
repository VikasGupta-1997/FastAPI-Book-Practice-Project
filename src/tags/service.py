from .schema import CreateTag
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from .models import Tag
from src.errors.base import DatabaseError, DuplicateResource

class TagServices:
    async def get_tag_by_name(self, name: str, session: AsyncSession) -> Tag | None:
        result = await session.exec(select(Tag).where(Tag.name == name))
        return result.first()

    async def create_tag(self, tag_data: CreateTag, session: AsyncSession):
        try:
            t_data = tag_data.model_dump()
            if await self.get_tag_by_name(t_data["name"], session):
                raise DuplicateResource('Tag with this name already created!')
            tag = Tag(**t_data)
            session.add(tag)
            await session.commit()
            await session.refresh(tag)
            return tag
        except SQLAlchemyError as e:
            await session.rollback()
            raise DatabaseError(str(e))
        
    async def get_all_tags(self, session: AsyncSession):
        try:
            result = await session.exec(select(Tag).order_by(Tag.created_at))
            tags = result.scalars().all()
            return tags
        except SQLAlchemyError as e:
            await session.rollback()
            raise DatabaseError(str(e))