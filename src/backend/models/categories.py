from sqlalchemy.orm import Mapped, mapped_column , relationship , validates
from sqlalchemy import String

from ..database import Base
from .post_categories import post_categories
from .posts import Post


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    slug: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        index=True
    )

    posts : Mapped[list["Post"]] = relationship(
        secondary=post_categories,
        back_populates="categories"
    )