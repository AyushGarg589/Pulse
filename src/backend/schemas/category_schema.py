from pydantic import BaseModel, Field, field_validator, model_validator


class CategoryCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100
    )


class CategoryUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Category name cannot be null.")
        value = value.strip()
        if not value:
            raise ValueError("Category name cannot be empty.")
        return value

    @model_validator(mode="after")
    def require_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")
        return self


class CategoryResponse(BaseModel):
    id: int
    name: str
    slug: str

    class Config:
        from_attributes = True