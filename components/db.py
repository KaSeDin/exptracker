from pathlib import Path
from collections.abc import Generator
from components.config import settings
from sqlalchemy.orm import Session,sessionmaker
from sqlalchemy import create_engine,event

def _build_sqlite_url(db_path:Path) -> str:
    resolved=Path(db_path).resolve()
    resolved.parent.mkdir(parents=True,exist_ok=True)
    return f"sqlite:///{resolved}"

engine = create_engine(
    _build_sqlite_url(settings.db_path),
    connect_args={"check_same_thread":False},
)

@event.listens_for(engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON;")
    cursor.close()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)

def get_db() -> Generator[Session,None,None]:
    db=SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
