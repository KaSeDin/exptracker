from fastapi import Depends,APIRouter,Query
from typing import Annotated
from sqlalchemy.orm import Session
from components.db import get_db
import rest.expenses.dto as dto
import services.expenses as expenses
from fastapi import status

router=APIRouter(prefix="/expenses")
dbsession=Annotated[Session,Depends(get_db)]


@router.get("",response_model=dto.ExpensesListResponse,status_code=status.HTTP_200_OK)
def get_all_expenses(db:dbsession,category_id:str | None = Query(default=None),from_date:str | None = Query(default=None),to_date:str | None = Query(default=None),):
    return expenses.get_all_expenses(category_id=category_id,from_date=from_date,to_date=to_date,db=db)

@router.get("/{id}",response_model=dto.ExpensesResponse,status_code=status.HTTP_200_OK)
def get_expense_by_id(id:str,db:dbsession):
    return expenses.get_expense_by_id(id,db)

@router.post("",response_model=dto.ExpensesResponse,status_code=status.HTTP_201_CREATED)
def create_expenses(data:dto.ExpenseCreate,db:dbsession):
    return expenses.create_expense(data,db)

@router.put("/{id}",response_model=dto.ExpensesResponse,status_code=status.HTTP_200_OK)
def update_expense_by_id(id:str,data:dto.ExpenseUpdate,db:dbsession):
    return expenses.update_expense(id,data,db)

@router.delete("/{id}",response_model=None,status_code=status.HTTP_204_NO_CONTENT)
def delete_expense_by_id(id:str,db:dbsession):
    return expenses.delete_expense_by_id(id,db)