from typing import Annotated, TypedDict

from fastapi import Depends
from sqlalchemy.orm import Session

from components.db import get_db


class GraphQLContext(TypedDict):
    db: Session


def get_context(db: Annotated[Session, Depends(get_db)]) -> GraphQLContext:
    return {"db": db}