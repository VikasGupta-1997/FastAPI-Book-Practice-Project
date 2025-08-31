from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from sqlmodel import SQLModel
import os
from src.config.settings import Config

engine: AsyncEngine = create_async_engine(Config.DATABASEURL, echo=False)

SessionLocal = sessionmaker(bind=engine,class_= AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        import src.models
        # from src.db.models import Book  # Import all models here
        if os.getenv("ENV") != "production":
            await conn.run_sync(SQLModel.metadata.create_all)
        else:
            await conn.execute(text("SELECT 1"))  # Just test the DB connection

async def get_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
