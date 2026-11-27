import strawberry
from strawberry.fastapi import GraphQLRouter
from graphql_api.queries import Query
from graphql_api.mutations import Mutation
from graphql_api.context import get_context

schema=strawberry.Schema(query=Query,mutation=Mutation)
graphql_router=GraphQLRouter(schema,context_getter=get_context)