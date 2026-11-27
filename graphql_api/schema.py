import strawberry
from strawberry.fastapi import GraphQLRouter
from graphql_api.queries import Query,get_context

schema=strawberry.Schema(query=Query)
graphql_router=GraphQLRouter(schema,context_getter=get_context)