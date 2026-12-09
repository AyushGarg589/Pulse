from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from ..database import Base
from .post_categories import post_categories

if TYPE_CHECKING:
    from .categories import Category
    from .users import User


class Post(Base):
    __tablename__ = "posts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'published')",
            name="ck_posts_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200))
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    author: Mapped["User"] = relationship(
        back_populates="posts"
    )
    categories: Mapped[list["Category"]] = relationship(
        secondary="post_categories",
        back_populates="posts",
    )
    created_at: Mapped[datetime] = mapped_column(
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

    views: Mapped[int] = mapped_column(
        default=0,
        server_default="0",
    )

    @validates("status")
    def validate_status(self, key: str, value: str) -> str:
        if value not in {"draft", "published"}:
            raise ValueError("Post status must be 'draft' or 'published'.")
        return value