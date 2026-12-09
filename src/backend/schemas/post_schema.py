from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator , PositiveInt

from .category_schema import CategoryResponse


class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    category_ids : list[PositiveInt] | None = Field(default=None , min_length=1)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty.")
        return value

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Content cannot be empty.")
        return value


class PostResponseDataSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    content: str
    status: Literal["draft", "published"]
    views: int
    categories: list[CategoryResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class PostResponse(BaseModel):
    status: Literal["success"]
    message: str
    data: PostResponseDataSchema | list[PostResponseDataSchema] | None = None


class PostUpdateSchema(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1)
    category_ids : list[PositiveInt] | None = Field(default=None)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Title cannot be null.")
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty.")
        return value

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Content cannot be null.")
        if not value.strip():
            raise ValueError("Content cannot be empty.")
        return value

    @model_validator(mode="after")
    def require_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")
        return self

