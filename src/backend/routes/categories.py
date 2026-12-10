from fastapi import APIRouter , Depends , Path 
from sqlalchemy.orm import Session
from typing import Annotated

from ..schemas.category_schema import CategoryCreate , CategoryUpdate
from ..schemas.pagination import PaginationParams
from ..dependencies import get_db , get_pagination
from ..models.categories import Category
from ..models.posts import Post
from ..utils.slug import generate_category_slug
from ..utils.services import clean_name
from ..utils.response import success_response
from ..exceptions import (
    CategoryAlreadyExistsException,
    CategoryNotFoundException,
)

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)

"""==========================================================================================================================================
                                                        CREATE CATEGORY 
=========================================================================================================================================="""
@router.post("/")
def create_category(
    category_data : CategoryCreate,
    db : Session = Depends(get_db)
):
    existing_category = (
        db.query(Category)
        .filter(Category.name == category_data.name)
        .first()
    )

    if existing_category:
        raise CategoryAlreadyExistsException()

    name = clean_name(category_data.name)

    category = Category(
        name = name,
        slug = generate_category_slug(category_data.name)
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return success_response(
        "Category created successfully.",
        category
    )


"""==========================================================================================================================================
                                                        GET CATEGORY 
=========================================================================================================================================="""
@router.get("/")
def get_categories(
    db: Session = Depends(get_db)
):

    categories = (
        db.query(Category)
        .all()
    )

    return success_response(
        "Categories fetched successfully.",
        categories
    )


"""==========================================================================================================================================
                                                        GET CATEGORY BY SLUG  
=========================================================================================================================================="""
@router.get("/{slug}")
def get_category_by_slug(
    slug : Annotated[
                str , 
                Path(
                    min_length=8,
                    max_length=200,
                    pattern="^[a-z0-9-]+$",
                    examples=["slug_category-8asre78g"]
                )
            ],
    db : Session = Depends(get_db)
):
    category = (
        db.query(Category)
        .filter(Category.slug == slug)
        .first()
    )

    if not category: 
        raise CategoryNotFoundException()

    return success_response(
        "Category fetched Successfully.",
        category 
    )


"""==========================================================================================================================================
                                                        UPDATE CATEGORY BY SLUG  
=========================================================================================================================================="""
@router.patch("/{slug}")
def update_category_by_slug(
    slug : Annotated[
                    str , 
                    Path(
                        min_length=8,
                        max_length=200,
                        pattern="^[a-z0-9-]+$",
                        examples=["slug_category-8asre78g"]
                    )
                ],
    category_data : CategoryUpdate,
    db : Session = Depends(get_db),
):
    existing_category = (
        db.query(Category)
        .filter(Category.slug == slug)
        .first()
    )

    if not existing_category: 
        raise CategoryNotFoundException()

    updated_data = category_data.model_dump(
        exclude_unset=True 
    )

    if "name" in updated_data:
        name = updated_data["name"]
        duplicate_name = (
            db.query(Category)
            .filter(
                Category.name == name,
                Category.id != existing_category.id,
            )
            .first()
        )
        if duplicate_name:
            raise CategoryAlreadyExistsException()

        slug = generate_category_slug(name)
        duplicate_slug = (
            db.query(Category)
            .filter(
                Category.slug == slug,
                Category.id != existing_category.id,
            )
            .first()
        )
        if duplicate_slug:
            raise CategoryAlreadyExistsException()

        existing_category.name = name
        existing_category.slug = slug

    db.commit()
    db.refresh(existing_category)

    return success_response(
        "Category Data Updated Successfully",
        existing_category
    )


"""==========================================================================================================================================
                                                        DELETE CATEGORY BY SLUG  
=========================================================================================================================================="""
@router.delete("/{slug}")
def delete_category_by_slug(
    slug : Annotated[
                str , 
                Path(
                    min_length=8,
                    max_length=200,
                    pattern="^[a-z0-9-]+$",
                    examples=["slug_category-8asre78g"]
                )
            ],
    db : Session = Depends(get_db)
):
    is_category_exists = (
        db.query(Category)
        .filter(Category.slug == slug)
        .first()
    )

    if not is_category_exists: 
        raise CategoryNotFoundException()

    db.delete(is_category_exists)
    db.commit()

    return success_response(
        "Category deleted Successfully"
    )




