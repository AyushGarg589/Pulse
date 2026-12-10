from fastapi import APIRouter, Depends, Path, Query, status
from typing import Annotated
from sqlalchemy.orm import Session 
from sqlalchemy import and_ , or_ , case , func 

from ..database import get_db
from ..models.posts import Post
from ..models.users import User
from ..models.categories import Category
from ..dependencies import get_current_user , get_pagination
from ..schemas.post_schema import PostResponse , PostCreate , PostUpdateSchema 
from ..schemas.pagination import PaginationParams 
from ..utils.slug import generate_unique_slug
from ..utils.response import success_response
from ..exceptions import PostNotFoundException , InvalidCategoryIdsException


router = APIRouter(
    prefix="/blog",
    tags=["Blog"]
)


"""=======================================================================================================================================
                                                BLOGS DATA DASHBOARD 
======================================================================================================================================="""
@router.get("/dashboard")
def dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

  counts = (
      db.query(
          func.count(case((Post.status == "published", 1))).label("published"),
          func.count(case((Post.status == "draft", 1))).label("draft"),
          func.coalesce(func.sum(Post.views) , 0).label("total_views"),
      )
      .filter(Post.author_id == current_user.id)
      .first()
  )

  published_blogs = counts.published or 0
  draft_blogs = counts.draft or 0
  total_blogs = published_blogs + draft_blogs
  total_views = total_views or 0 

  return success_response(
      "Data fetched Successfully",
      {
          "published_blogs_count": published_blogs,
          "draft_blogs_count": draft_blogs,
          "total_blogs_count": total_blogs,
          "total_views": total_views,
      },
  )



"""=======================================================================================================================================
                                                CREATE BLOGS
======================================================================================================================================="""
@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_blog(
    blog_data : PostCreate,
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    requested_ids = set(blog_data.category_ids or [])

    categories = (
        db.query(Category)
        .filter(Category.id.in_(requested_ids))
        .all()
        if requested_ids
        else []
    )

    if len(categories) != len(requested_ids):
        raise InvalidCategoryIdsException()
    
    new_blog = Post(
        title=blog_data.title,
        slug=generate_unique_slug(blog_data.title),
        content=blog_data.content,
        author_id=current_user.id,
        categories=categories
    )

    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)

    return success_response(
        "Post created successfully.",
        new_blog
    )



"""=======================================================================================================================================
                                                FETCH ALL BLOGS
======================================================================================================================================="""
@router.get("/all-blogs" , response_model=PostResponse)
def get_all_blogs(
    search: str | None = Query(default=None, max_length=100),
    pagination: PaginationParams = Depends(get_pagination),
    db : Session = Depends(get_db)
):
    query = (
        db.query(Post)
        .filter(Post.status == "published")
    )

    if search and search.strip():
        search_term = (
            search.strip()
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )
        pattern = f"%{search_term}%"
        query = query.filter(
            or_(
                Post.title.ilike(pattern, escape="\\"),
                Post.content.ilike(pattern, escape="\\")
            )
        )

    all_posts = (
        query.order_by(Post.created_at.desc(), Post.id.desc())
        .offset(pagination.skip)
        .limit(pagination.limit)
        .all()
    )

    return success_response(
        "Published posts fetched successfully.",
        all_posts
    )



"""==========================================================================================================================================
                                                SEARCH BLOG BY CATEGORY  
=========================================================================================================================================="""
@router.get("/category/{category}", response_model=PostResponse)
def get_category_blogs(
    category : Annotated[
        str, 
        Path(
            min_length=1, 
            max_length=50,
            examples=["tech" , "entertainment" , "Web Development"]
        )
    ],
    pagination : PaginationParams = Depends(get_pagination),
    db : Session = Depends(get_db)
):
    posts = (
        db.query(Post)
        .filter(
            Post.status == "published",
            Post.categories.any(
                or_(
                    Category.slug == category,
                    Category.name == category,
                )
            ),
        )
        .order_by(Post.updated_at.desc())
        .offset(pagination.skip)
        .limit(pagination.limit)
        .all()
    )

    return success_response(
        "Blogs fetched Successfully",
        posts
    )



"""=======================================================================================================================================
                                                FETCH CURRENT USER BLOGS
======================================================================================================================================="""
@router.get("/" , response_model=PostResponse)
def current_user_blogs(
    pagination : PaginationParams = Depends(get_pagination),
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    get_current_user_blogs = (
        db.query(Post)
        .filter(Post.author_id == current_user.id)
        .order_by(Post.created_at.desc(), Post.id.desc())
        .offset(pagination.skip)
        .limit(pagination.limit)
        .all()
    )

    return success_response(
        "Your posts fetched successfully.",
        get_current_user_blogs
    )



"""=======================================================================================================================================
                                                CURRENT USER - DRAFT BLOGS/POSTS
======================================================================================================================================="""
@router.get("/drafts", response_model=PostResponse)
def get_draft_blog(
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db),
    pagination : PaginationParams = Depends(get_pagination)
):
    draft_blogs = (
        db.query(Post)
        .filter(
            and_(
                Post.status == "draft", 
                Post.author_id == current_user.id
            )
        )
        .order_by(Post.created_at.desc(), Post.id.desc())
        .offset(pagination.skip)
        .limit(pagination.limit)
        .all()
    )

    return success_response(
        "Your draft posts fetched successfully.",
        draft_blogs
    )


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

    category_ids = updated_data.pop("category_ids", None)

    if "category_ids" in post_data.model_fields_set and category_ids is not None:
        requested_ids = set(category_ids)

        categories = (
            db.query(Category)
            .filter(Category.id.in_(requested_ids))
            .all()
            if requested_ids
            else []
        )

        if len(categories) != len(requested_ids):
            raise InvalidCategoryIdsException()

        get_blog.categories = categories

    for key, val in updated_data.items():
        setattr(get_blog, key, val)

    db.commit()
    db.refresh(get_blog)

    return success_response(
        "Post updated successfully.",
        get_blog
    )


"""=======================================================================================================================================
                                                GET BLOG BY SLUG
======================================================================================================================================="""
@router.get("/{slug}" , response_model=PostResponse)
def get_blog_by_slug(
    slug : Annotated[
            str , 
            Path(
                min_length=1,
                max_length=200,
                pattern="^[a-z0-9-]+$",
                examples=["my-first-blog-post-8asre78g"]
            )
        ],
    pagination: PaginationParams = Depends(get_pagination),
    db : Session = Depends(get_db)
):

    get_blog = (
        db.query(Post)
        .filter(
            and_(
                Post.status == "published",
                Post.slug == slug
            )
        )
        .first()
    )

    if get_blog:
        get_blog.views += 1
        db.commit()
        db.refresh(get_blog)

        return success_response(
            "Post fetched successfully.",
            get_blog
        )

    category = (
        db.query(Category)
        .filter(Category.slug == slug)
        .first()
    )
    if not category:
        raise PostNotFoundException()

    category_posts = (
        db.query(Post)
        .filter(
            Post.status == "published",
            Post.categories.any(Category.id == category.id),
        )
        .order_by(Post.updated_at.desc())
        .offset(pagination.skip)
        .limit(pagination.limit)
        .all()
    )
    return success_response(
        "Blogs fetched Successfully",
        category_posts
    )


"""=======================================================================================================================================
                                                DELETE BLOG BY SLUG
======================================================================================================================================="""
@router.delete("/{slug}", response_model=PostResponse, status_code=status.HTTP_200_OK)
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

    return success_response(
        "Post deleted successfully."
    )


"""=======================================================================================================================================
                                                PUBLISH BLOG BY SLUG
======================================================================================================================================="""
@router.patch("/{slug}/publish", response_model=PostResponse)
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

    if blog.status != "published":
        blog.status = "published"
        db.commit()
        db.refresh(blog)

    return success_response(
        "Post published successfully.",
        blog,
    )




