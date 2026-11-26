from fastapi import FastAPI,Depends
from components.config import settings
from components.db import db,get_db
from fastapi.middleware.cors import CORSMiddleware
from typing import Annotated
import sqlite3

async def lifespan(app:FastAPI):
    with db.session() as conn:
        fk_enabled=conn.execute("PRAGMA foreign_keys;").fetchone()[0]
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

@app.get("/health")
def health_check(conn:Annotated[sqlite3.Connection,Depends(get_db)]):
    conn.execute("SELECT 1;").fetchone()
    return {
        "status": "ok",
        "app": settings.app_name,
        "db_path": str(settings.db_path),
    }