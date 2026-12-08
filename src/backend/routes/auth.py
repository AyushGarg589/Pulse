from fastapi import APIRouter , Depends 
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

from ..database import get_db
from ..models.users import User
from ..schemas.user_schema import (
    UserCreate,
    UserLogin
)
from ..auth import (
    hash_password, 
    verify_password,
    create_access_token,
    verify_token
)
from ..exceptions import (
    EmailAlreadyExistsException,
    UnauthorizedException,
    UserNotFoundException
)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


"""==========================================================================================================
                                        USER - REGISTER 
=========================================================================================================="""
@router.post("/register")
def user_register(
    user_data : UserCreate,
    db : Session = Depends(get_db)
): 
    existing_user = (
        db.query(User)
        .filter(User.email == user_data.email)
        .first()
    )

    if existing_user: 
        raise EmailAlreadyExistsException()

    new_user = User(
        username=user_data.username,
        email=user_data.email, 
        password=hash_password(user_data.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "status" : "Success",
        "message" : "User Registered Successfully"
    }


"""==========================================================================================================
                                        USER - LOGIN 
=========================================================================================================="""
@router.post("/login")
def user_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    existing_user = (
        db.query(User)
        .filter(User.email == form_data.username)
        .first()
    )

    if not existing_user:
        raise UnauthorizedException()

    if not verify_password(
        form_data.password,
        existing_user.password
    ):
        raise UnauthorizedException()

    access_token = create_access_token(
        {
            "sub": str(existing_user.id)
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }