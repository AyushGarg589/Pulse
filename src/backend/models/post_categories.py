from sqlalchemy import (
    Table, 
    Column, 
    ForeignKey
)

from ..database import Base 

post_categories = Table(
    "post_categories",
    Base.metadata, 

    Column(
        "post_id",
        ForeignKey("posts.id", ondelete="CASCADE"),
        primary_key=True 
    ), 

    Column(
        "category_id",
        ForeignKey("categories.id", ondelete="CASCADE"),
        primary_key=True
    )
)