from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pathlib import Path
from app.config import get_config

engine = None
SessionLocal = None
Base = declarative_base()

def init_db():
    global engine, SessionLocal
    cfg = get_config()
    db_path = Path(cfg.database.path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    engine = create_engine(f"sqlite:///{db_path}", echo=False)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    from app.models import Base as ModelBase
    ModelBase.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
