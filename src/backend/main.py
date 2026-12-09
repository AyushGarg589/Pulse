from fastapi import FastAPI

from .routes.user import router as user_router
from .routes.auth import router as auth_router
from .routes.post import router as blog_router 
from .routes.categories import router as categories_router

app = FastAPI()

app.include_router(user_router)
app.include_router(auth_router)
app.include_router(blog_router)
app.include_router(categories_router)

@app.get("/" , tags=["Home"])
def healthCheck():
    return {
        "message" : "This is a Health Check Route running fine."
    }

