from fastapi import FastAPI,Depends,APIRouter
from components.config import settings
from components.db import get_db,SessionLocal
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import Annotated
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import text
import rest.categories.controller as categories
import rest.expenses.controller as expenses
import rest.summary.controller as summary
from exception_handlers import register_exception_handler
from graphql_api.schema import graphql_router


async def lifespan(app:FastAPI):
    with SessionLocal() as conn:
        fk_enabled=conn.execute(text("PRAGMA foreign_keys;")).scalar_one()
        if fk_enabled!=1:
            raise RuntimeError("Failed to enable SQLITE")
    yield 


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan
)
register_exception_handler(app)

if settings.debug:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

api_router = APIRouter(prefix="/api")

@app.get("/health")
def health_check(conn:Annotated[Session,Depends(get_db)]):
    return {
        "status": "ok",
        "app": settings.app_name,
        "db_path": str(settings.db_path),
    }


app.include_router(graphql_router,prefix="/graphql")
api_router.include_router(categories.router)
api_router.include_router(expenses.router)
api_router.include_router(summary.router)
app.include_router(api_router)
app.mount(
    "/",
    StaticFiles(directory=Path(__file__).resolve().parent / "static", html=True),
    name="frontend",
)
