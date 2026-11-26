from pathlib import Path
import sqlite3
from contextlib import contextmanager
from collections.abc import Generator
from components.config import settings

class Database:

    def __init__(self,db_path:Path) -> None:
        self.db_path=db_path

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True,exist_ok=True)
        conn=sqlite3.connect(self.db_path)
        conn.row_factory=sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @contextmanager
    def session(self) -> Generator[sqlite3.Connection,None,None]:
        conn=self._connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_db(self) -> Generator[sqlite3.Connection,None,None]:
        with self.session() as conn:
            yield conn

db = Database(settings.db_path)
get_db=db.get_db