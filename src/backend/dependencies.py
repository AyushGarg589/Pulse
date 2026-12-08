from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import get_db
from .auth import verify_token
from .models.users import User
from .exceptions import (
    UnauthorizedException,
    UserNotFoundException,
)


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:

    payload = verify_token(token)

    if payload is None:
        raise UnauthorizedException()

    user_id = payload.get("sub")

    if not isinstance(user_id, str) or not user_id.isascii() or not user_id.isdecimal():
        raise UnauthorizedException()

    try:
        user_id = int(user_id)
    except ValueError:
        raise UnauthorizedException() from None

    if user_id < 1 or user_id > 9223372036854775807:
        raise UnauthorizedException()

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if user is None:
        raise UserNotFoundException()

    return user