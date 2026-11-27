import strawberry
from strawberry.types import Info
from typing import Annotated
from fastapi import Depends
from components.db import get_db
from graphql_api.inputs import ExpenseInput
from graphql_api.types import ExpensesResponse
from services.expenses import create_expense,delete_expense_by_id
from graphql_api.context import GraphQLContext
from rest.expenses.dto import ExpenseCreate

@strawberry.type
class Mutation:

    @strawberry.mutation
    def addExpense(self,info:Info[GraphQLContext],data:ExpenseInput) -> ExpensesResponse:
        expense_data = ExpenseCreate.model_validate(data)
        return create_expense(db=info.context["db"],data=expense_data)

    @strawberry.mutation
    def deleteExpense(self,info:Info[GraphQLContext],expenseId:str) -> bool:
        return delete_expense_by_id(db=info.context["db"],id=expenseId)
    
    