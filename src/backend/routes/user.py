from fastapi import APIRouter, Depends

from ..dependencies import get_current_user
from ..models.users import User
from ..schemas.user_schema import UserResponse

router = APIRouter(
    prefix="/user",
    tags=["User"]
)


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user : User = Depends(get_current_user)
): 
    return current_user