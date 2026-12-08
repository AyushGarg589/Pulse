from fastapi import HTTPException, status


class UnauthorizedException(HTTPException):
    def __init__(
        self,
        detail: str = "Invalid email or password"
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "message": detail,
                "error_code": "UNAUTHORIZED"
            }
        )


class UserNotFoundException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "message": "User not found",
                "error_code": "USER_NOT_FOUND"
            }
        )


class EmailAlreadyExistsException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "success": False,
                "message": "Email already exists",
                "error_code": "EMAIL_ALREADY_EXISTS"
            }
        )


class PostNotFoundException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "message": "Post not found",
                "error_code": "POST_NOT_FOUND"
            }
        )