import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from jose import JWTError, jwt
from passlib.context import CryptContext


load_dotenv(Path(__file__).resolve().parents[2] / ".env")

SECRET_KEY = os.environ.get("JWT_SECRET_KEY")
if SECRET_KEY is None:
    raise RuntimeError("JWT_SECRET_KEY must be configured before starting the backend.")
if len(SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError("JWT_SECRET_KEY must contain at least 32 bytes.")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


"""=============================================================================================================================
                                                PASSWORD - HASHING
============================================================================================================================="""
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


"""=============================================================================================================================
                                                VERIFY - PASSWORD 
============================================================================================================================="""
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return pwd_context.verify(
        plain_password,
        hashed_password
    )


"""=============================================================================================================================
                                                CREATE ACCESS TOKEN 
============================================================================================================================="""
def create_access_token(
    data: dict
):
    to_encode = data.copy()

    expire = datetime.now(
        timezone.utc
    ) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "type": "access_token",
        "exp": expire
    })

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


"""=============================================================================================================================
                                                DECODE ACCESS TOKEN 
============================================================================================================================="""
def verify_token(token: str):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if payload.get("type") != "access_token":
            return None

        return payload

    except JWTError:
        return None