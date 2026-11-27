import strawberry
from graphql_api.types import ExpensesListResponse


@strawberry.types
class Query:

    @strawberry.field
    def expenses(self) -> ExpensesListResponse:
        return ExpensesListResponse(expenses=None,total=0)