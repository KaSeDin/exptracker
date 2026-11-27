import strawberry
from sqlalchemy.orm import Session
from graphql_api.types import ExpensesListResponse,ExpensesResponse,CategoryResponse,CategoryExpensesListResponse,CategoryExpenseResponse
from services import expenses
import services.categories as catser
from strawberry.types import Info
from typing import Annotated
from fastapi import Depends
from components.db import get_db

class GraphQLContext():
    db:Session

def get_context(db: Annotated[Session, Depends(get_db)]) -> GraphQLContext:
    return {"db": db}


@strawberry.type
class Query:

    @strawberry.field
    def expenses(self,info:Info[GraphQLContext],category_id:str | None=None,from_date:str | None= None,to_date: str | None = None) -> ExpensesListResponse:
        result= expenses.get_all_expenses(db=info.context["db"],category_id=category_id,from_date=from_date,to_date=to_date)
        return ExpensesListResponse(
            expenses=[
                ExpensesResponse(
                    id=item.id,
                    amount=item.amount,
                    description=item.description,
                    spent_on=item.spent_on,
                    created_at=item.created_at,
                    category=CategoryResponse(
                        id=item.category.id,
                        name=item.category.name,
                        created_at=item.category.created_at,
                    ),
                )
                for item in result.expenses
            ],
            total=result.total
        )


    @strawberry.field
    def categories(self,info:Info[GraphQLContext],category_id:str | None=None) -> list[CategoryExpensesListResponse]:
        categories = catser.get_all_categories(info.context["db"]).items

        if category_id is not None:
            categories = [category for category in categories if category.id == category_id]

        result = []
        for category in categories:
            expense_result = expenses.get_all_expenses(
                db=info.context["db"],
                category_id=category.id,
            )
            result.append(
                CategoryExpensesListResponse(
                    id=category.id,
                    name=category.name,
                    expenses=[
                        CategoryExpenseResponse(
                            id=item.id,
                            amount=item.amount,
                            description=item.description,
                            spent_on=item.spent_on,
                        )
                        for item in expense_result.expenses
                    ],
                    total=expense_result.total,
                )
            )

        return result