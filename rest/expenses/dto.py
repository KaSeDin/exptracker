from pydantic import BaseModel,ConfigDict,Field
from rest.categories.dto import CategoryResponse
from datetime import datetime,timezone,date

class ExpensesResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id: str
    amount: int 
    description: str
    spent_on: str
    created_at: str
    category: CategoryResponse

class ExpensesListResponse(BaseModel):
    id: str | None = None
    name: str | None = None
    expenses: list[ExpensesResponse]
    total: int

class ExpenseCreate(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    amount: int = Field(...,gt=0)
    description: str = Field(..., min_length=1, max_length=100)
    category_id: str 
    spent_on: datetime | None = None

class ExpenseUpdate(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    amount: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, min_length=1, max_length=100)
    category_id: str | None = None

