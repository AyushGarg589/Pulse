from fastapi import HTTPException, status

"""========================================================================================================================================
                                                        USER BASED EXCEPTIONS 
========================================================================================================================================"""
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

"""========================================================================================================================================
                                                        POST BASED EXCEPTIONS 
========================================================================================================================================"""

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

class DraftNotFoundException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail={
                "success" : False,
                "message" : "Draft not found",
                "error_code" : "DRAFT_NOT_FOUND"
            }
        )


"""========================================================================================================================================
                                                        CATEGORY BASED EXCEPTIONS 
========================================================================================================================================"""

class CategoryNotFoundException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )


class CategoryAlreadyExistsException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists"
        )


class CategoryInUseException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category is associated with existing posts"
        )


class InvalidCategoryException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid category"
        )

class InvalidCategoryIdsException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more category IDs are invalid"
        )