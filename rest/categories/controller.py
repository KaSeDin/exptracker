from fastapi import Depends,APIRouter
from typing import Annotated
from sqlalchemy.orm import Session
from components.db import get_db
import rest.categories.dto as dto
import services.categories as categories
from fastapi import status

router=APIRouter(prefix="/categories")
dbsession=Annotated[Session,Depends(get_db)]


@router.get("",response_model=dto.CategoryListResponse,status_code=status.HTTP_200_OK)
def get_all_categories(db:dbsession):
    return categories.get_all_categories(db)

@router.get("/{id}",response_model=dto.CategoryResponse,status_code=status.HTTP_200_OK)
def get_category_by_id(id:str,db:dbsession):
    return categories.get_category_by_id(id,db)

@router.post("",response_model=dto.CategoryResponse,status_code=status.HTTP_201_CREATED)
def create_category(data:dto.CategoryCreate,db:dbsession):
    return categories.create_category(data,db)

@router.put("/{id}",response_model=dto.CategoryResponse,status_code=status.HTTP_200_OK)
def update_category_by_id(id:str,data:dto.CategoryCreate,db:dbsession):
    return categories.update_category(id,data,db)

@router.delete("/{id}",response_model=None,status_code=status.HTTP_204_NO_CONTENT)
def delete_category_by_id(id:str,db:dbsession):
    return categories.delete_category_by_id(id,db)