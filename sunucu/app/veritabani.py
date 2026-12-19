from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.ayarlar import ayarlar

# SQLite varsayılan olarak bağlantıyı tek thread'e kilitler; FastAPI istekleri farklı thread'lerde çalışır.
engine = create_engine(ayarlar.database_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
