import os

# app import edilmeden önce: .env olmayan ortamda (CI) da ayarlar yüklenebilsin.
# HS256 en az 32 baytlık anahtar ister; kısası PyJWT'de InsecureKeyLengthWarning verir.
os.environ.setdefault("SECRET_KEY", "test-anahtari-yalnizca-testler-icin-32-bayt-ustu")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.guvenlik import token_olustur
from app.main import app
from app.modeller import Kategori, Kullanici
from app.veritabani import Base, get_db


@pytest.fixture
def db():
    # StaticPool: tüm bağlantılar aynı bellek içi DB'yi görür; yoksa her bağlantı boş DB açar.
    test_engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(test_engine)
    oturum = sessionmaker(bind=test_engine, autoflush=False)()
    try:
        yield oturum
    finally:
        oturum.close()
        test_engine.dispose()


@pytest.fixture
def kategori(db):
    # Her ürünün bir kategorisi olmak zorunda (kategori_id NOT NULL).
    kategori = Kategori(ad="Genel")
    db.add(kategori)
    db.commit()
    return kategori


@pytest.fixture
def istemci(db):
    app.dependency_overrides[get_db] = lambda: db
    # "with" kullanılmıyor: lifespan çalışmasın, gerçek restoran.db oluşmasın.
    yield TestClient(app)
    app.dependency_overrides.clear()


def _baslik(db, eposta: str, rol: str) -> dict[str, str]:
    # bcrypt atlanır (yavaş): bu kullanıcılar /auth/token ile giriş yapmaz, token doğrudan üretilir.
    kullanici = Kullanici(ad=rol, eposta=eposta, sifre_hash="-", rol=rol)
    db.add(kullanici)
    db.commit()
    return {"Authorization": f"Bearer {token_olustur(kullanici.id)}"}


@pytest.fixture
def musteri_basligi(db):
    return _baslik(db, "musteri@ornek.com", "musteri")


@pytest.fixture
def baska_musteri_basligi(db):
    return _baslik(db, "baska@ornek.com", "musteri")


@pytest.fixture
def personel_basligi(db):
    return _baslik(db, "personel@ornek.com", "personel")
