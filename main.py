from fastapi import FastAPI,Depends,APIRouter
from components.config import settings
from components.db import get_db,SessionLocal
from fastapi.middleware.cors import CORSMiddleware
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import text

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