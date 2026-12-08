from fastapi import FastAPI

from .database import Base, engine
from .models import posts as _posts

from .routes.user import router as user_router
from .routes.auth import router as auth_router
from .routes.post import router as blog_router 

app = FastAPI()

app.include_router(user_router)
app.include_router(auth_router)
app.include_router(blog_router)

Base.metadata.create_all(bind=engine)

@app.get("/" , tags=["Home"])
def healthCheck():
    return {
        "message" : "This is a Health Check Route running fine."
    }

