from sqlalchemy import select
from sqlalchemy.orm import Session
import rest.categories.dto as dto
from models import Category,Expenses
import exceptions
from sqlalchemy.exc import IntegrityError,SQLAlchemyError
from collections import defaultdict

def get_categories_by_name(name:str,db:Session) -> dto.CategoryResponse:
    stmt= (select(Category).where(Category.name==name)).where(Category.is_deleted==0)
    categories=db.scalars(stmt).first()
    if categories is None :
        return None
    return dto.CategoryResponse.model_validate(categories)

def get_all_categories(db:Session) -> dto.CategoryListResponse:
    stmt= (select(Category).where(Category.is_deleted==0).order_by(Category.name.asc()))
    categories=db.scalars(stmt).all()
    return dto.CategoryListResponse(items=categories,total=len(categories))

def get_category_by_id(id:str,db:Session) -> dto.CategoryResponse:
    stmt= (select(Category).where(Category.id==id).where(Category.is_deleted==0))
    categories=db.scalars(stmt).first()
    if categories is None:
        raise exceptions.NotFoundError(f"The given category id cannot be found")
    return dto.CategoryResponse.model_validate(categories)


def create_category(data: dto.CategoryCreate, db: Session) -> dto.CategoryResponse:
    category = Category(name=data.name.strip())
    db.add(category)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise exceptions.ConflictError(f"Category '{data.name.strip()}' already exists.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise exceptions.PersistenceError("Failed to create category.") from exc

    db.refresh(category)
    return dto.CategoryResponse.model_validate(category)

def update_category(id:str,data:dto.CategoryCreate,db:Session) -> dto.CategoryResponse:
    stmt= (select(Category).where(Category.id==id).where(Category.is_deleted==0))
    category=db.scalars(stmt).first()
    if category is None:
        raise exceptions.NotFoundError(f"The given category id cannot be found")
    updates = data.model_dump(exclude_unset=True)
    if "name" in updates and updates["name"] is not None:
        category.name = updates["name"].strip()
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise exceptions.ConflictError("Category update violates a uniqueness or check constraint.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise exceptions.PersistenceError("Unexpected database error during update.") from exc

    db.refresh(category)
    return dto.CategoryResponse.model_validate(category)

def delete_category_by_id(id:str,db:Session) -> None:
    stmt= (select(Category).where(Category.id==id).where(Category.is_deleted==0))
    category=db.scalars(stmt).first()
    if category is None:
        raise exceptions.NotFoundError(f"The given category id cannot be found")
    category.is_deleted = 1
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise exceptions.ConflictError(f"Cannot delete category '{category.name}' due to existing foreign key references.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise exceptions.PersistenceError("Failed to delete category due to a database error.") from exc
