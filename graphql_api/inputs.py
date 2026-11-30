import strawberry
from datetime import datetime,timezone,date

@strawberry.input
class ExpenseInput:
    amount: int 
    description: str | None = None
    category_id: str 
    spent_on: datetime | None = None
    

