from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, DateTime, ForeignKey, func
from datetime import datetime
from typing import TYPE_CHECKING


from ..database import Base

if TYPE_CHECKING:
    from .users import User


class Post(Base):
    __tablename__ = "posts"

    id : Mapped[int] = mapped_column(primary_key=True , autoincrement=True)
    title : Mapped[str] = mapped_column(String(200))
    slug : Mapped[str] = mapped_column(String(200) , unique=True , index=True , nullable=False)
    content: Mapped[str | None] = mapped_column(Text, nullable=False)
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    author: Mapped["User"] = relationship(
        back_populates="posts"
    )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default="draft"
    )