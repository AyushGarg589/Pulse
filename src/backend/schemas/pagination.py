from pydantic import BaseModel


class PaginationParams(BaseModel):
    page: int
    limit: int
    skip: int