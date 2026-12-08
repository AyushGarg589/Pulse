from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship


from ..database import Base

if TYPE_CHECKING:
    from .posts import Post


class User(Base): 
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username : Mapped[str] = mapped_column(String(50) , nullable=False)
    email : Mapped[str] = mapped_column(String(255) , unique=True , index=True , nullable=False)
    password : Mapped[str] = mapped_column(String(255))

    """ One to Many Relationship"""
    posts: Mapped[list["Post"]] = relationship(back_populates="author")
    
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )