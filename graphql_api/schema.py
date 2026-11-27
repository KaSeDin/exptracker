import strawberry
from strawberry.fastapi import GraphQLRouter
from graphql_api.queries import Query

schema=strawberry.Schema(query=Query)
graphql_router=GraphQLRouter(schema)