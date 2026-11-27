import strawberry


@strawberry.type
class CategoryResponse:
    id: str
    name: str
    created_at: str

@strawberry.type
class ExpensesResponse:
    id: str
    amount: int 
    description: str
    spent_on: str
    created_at: str
    category: CategoryResponse | None = None


@strawberry.type
class CategoryExpenseResponse:
    id: str
    amount: int
    description: str
    spent_on: str


@strawberry.type
class ExpensesListResponse:
    expenses: list[ExpensesResponse] | None = None
    total: int | None = None

@strawberry.type
class CategoryExpensesListResponse:
    id: str | None = None
    name: str | None = None
    expenses: list[CategoryExpenseResponse] | None = None
    total: int | None = None
