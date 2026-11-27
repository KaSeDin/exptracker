import strawberry

@strawberry.input
class ExpenseInput:
    amount: int 
    description: str | None = None
    category_id: str 
    spent_on: str | None = None
    

