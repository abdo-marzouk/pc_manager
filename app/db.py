import os
from pathlib import Path
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db_models import Base

BASE_DIR = Path(__file__).resolve().parent.parent
db_dir_path = BASE_DIR / "db"
default_db_file_path = db_dir_path / "pc_manager.db"

DB_FILE_PATH = Path(os.environ.get("DB_FILE_PATH", default_db_file_path))

engine = create_engine(
    url=f"sqlite:///{DB_FILE_PATH}",
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(engine)


def init_db() -> None:
    DB_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)

def engine_close() -> None:
    engine.dispose()

def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
