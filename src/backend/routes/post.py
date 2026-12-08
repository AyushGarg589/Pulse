from fastapi import APIRouter , Depends , Path , status
from typing import Annotated
from sqlalchemy.orm import Session 
from sqlalchemy import and_

from ..database import get_db
from ..models.posts import Post
from ..models.users import User
from ..dependencies import get_current_user
from ..schemas.post_schema import PostResponse , PostCreate , PostUpdateSchema 
from ..utils.slug import generate_unique_slug
from ..exceptions import (
    PostNotFoundException
)


router = APIRouter(
    prefix="/blog",
    tags=["Blog"]
)

"""=======================================================================================================================================
                                                FETCH ALL BLOGS
======================================================================================================================================="""
@router.get("/all-blogs" , response_model=PostResponse)
def get_all_blogs(
    db : Session = Depends(get_db)
):
    all_posts = (
        db.query(Post).all()
    )

    if not all_posts:
        raise PostNotFoundException()

    return {
        "status" : "success",
        "message" : "All Records Fetched Successfully",
        "data" : all_posts
    }



"""=======================================================================================================================================
                                                CREATE BLOGS
======================================================================================================================================="""
@router.post("/" , response_model=PostResponse)
def create_blog(
    blog_data : PostCreate,
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    new_blog = Post(
        title=blog_data.title,
        slug=generate_unique_slug(blog_data.title),
        content=blog_data.content,
        author_id=current_user.id
    )

    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)

    return {
        "status" : "success",
        "message" : "Post Created Successfully",
        "data" : new_blog
    }


"""=======================================================================================================================================
                                                FETCH CURRENT USER BLOGS
======================================================================================================================================="""
@router.get("/" , response_model=PostResponse)
def current_user_blogs(
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    get_current_user_blogs = (
        db.query(Post)
        .filter(Post.author_id == current_user.id)
        .all()
    )

    if not get_current_user_blogs:
        raise PostNotFoundException()

    return {
        "status" : "success",
        "message" : "All Blogs are fetched Successfully",
        "data" : get_current_user_blogs
    }


"""=======================================================================================================================================
                                                UPDATE CURRENT USER BLOGS
======================================================================================================================================="""
@router.patch("/{slug}" , response_model=PostResponse)
def update_blog(
    slug : Annotated[
        str , 
        Path(
            min_length=8,
            max_length=200,
            pattern="^[a-z0-9-]+$",
            examples=["my-first-blog-post-8asre78g"]
        )
    ],
    post_data : PostUpdateSchema,
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    get_blog = (
        db.query(Post).filter(
            and_(
                current_user.id == Post.author_id,
                Post.slug == slug
            )
        ).first()
    )

    if not get_blog:
        raise PostNotFoundException()

    updated_data = post_data.model_dump(exclude_unset=True)

    for key , val in updated_data.items():
        setattr(get_blog , key , val)

    db.commit()
    db.refresh(get_blog)

    return {
        "status" : "success",
        "message" : "Blog Updated Successfully",
        "data" : get_blog
    }


"""=======================================================================================================================================
                                                GET BLOG BY SLUG
======================================================================================================================================="""
@router.get("/{slug}" , response_model=PostResponse)
def get_blog_by_slug(
    slug : Annotated[
            str , 
            Path(
                min_length=8,
                max_length=200,
                pattern="^[a-z0-9-]+$",
                examples=["my-first-blog-post-8asre78g"]
            )
        ],
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):

    get_blog = (
        db.query(Post)
        .filter(Post.slug == slug)
        .first()
    )

    if not get_blog:
        raise PostNotFoundException()

    return {
        "status" : "success",
        "message" : "Blog Fetched Successfully",
        "data" : get_blog
    }


"""=======================================================================================================================================
                                                DELETE BLOG BY SLUG
======================================================================================================================================="""
@router.delete("/{slug}" , status_code=status.HTTP_200_OK)
def delete_blog(
    slug : Annotated[
        str , 
        Path(
            min_length=8,
            max_length=200,
            pattern="^[a-z0-9-]+$",
            examples=["my-first-blog-post-8asre78g"]
        )
    ],
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    blog = (
        db.query(Post).filter(
            and_(
                Post.author_id == current_user.id,
                Post.slug == slug
            )
        ).first()
    )

    if not blog:
        raise PostNotFoundException()

    db.delete(blog)
    db.commit()

    return {
        "status" : "suceess",
        "message" : "Blog Deleted Successfully"
    }


"""=======================================================================================================================================
                                                PUBLISH BLOG BY SLUG
======================================================================================================================================="""
@router.patch("/{slug}/publish")
def publish_slug(
    slug : Annotated[
        str , 
        Path(
            min_length=8,
            max_length=200,
            pattern="^[a-z0-9-]+$",
            examples=["my-first-blog-post-8asre78g"]
        )
    ],
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    blog = (
        db.query(Post).filter(
            and_(
                Post.author_id == current_user.id,
                Post.slug == slug 
            )
        ).first()
    )

    if not blog:
        raise PostNotFoundException()
    
    blog.status = "published"

    db.commit()
    db.refresh(blog)

    return {
        "status" : "success",
        "message" : "Blog Published Successfully"
    }