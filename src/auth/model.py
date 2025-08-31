from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy import String, Boolean, UniqueConstraint
import uuid
from datetime import datetime, timedelta
from typing import Optional

from src.config.timestamp_mixin_model import TimestampMixin

class User(TimestampMixin, SQLModel, table=True):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("username", name="uq_users_username"),
        UniqueConstraint("email", name="uq_users_email"),
    )

    # ✅ Let SQLModel manage the PK; pgAdmin will show the key icon and Alembic sees it
    uid: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
        nullable=False,
    )

    # Keep lengths/validation in your Pydantic schema; index here for perf
    username: str = Field(index=True)
    email: str = Field(index=True)
    password_hash: str

    # Postgres ARRAY — use sa_column for DB-specific type
    # Provide BOTH a Python default (for app-level objects pre-commit)
    # and a server_default (for DB-level inserts)
    role: list[str] = Field(
        default_factory=lambda: ["user"],
        sa_column=Column(
            pg.ARRAY(String),
            nullable=False,
            server_default=pg.array(["user"]),
        ),
    )

    first_name: str
    last_name: str

    # DB-level default + NOT NULL
    is_verified: bool = Field(
        sa_column=Column(Boolean, nullable=False, server_default="false")
    )
    profile_image: Optional[str] = Field(default=None, nullable=True)

    def __repr__(self) -> str:
        return f"<User {self.username}>"
    
class RefreshToken(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True, index=True)
    user_id: str = Field(index=True)
    token: str = Field(index=True, unique=True)
    device_id: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime = Field(default_factory=lambda: datetime.utcnow() + timedelta(days=30))
    revoked: bool = Field(default=False)
    revoked_at: Optional[datetime] = None  
    def __repr__(self) -> str:
        return f"<RefreshToken {self.id}>"
    