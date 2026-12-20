from sqlalchemy import func, select

from app.modeller import Kategori, Kullanici, Masa, Urun
from app.tohum import tohumla


def sayilar(db):
    return [db.scalar(select(func.count()).select_from(m)) for m in (Kullanici, Kategori, Urun, Masa)]


def test_tohum_idempotent(db):
    tohumla(db)
    assert sayilar(db) == [2, 4, 6, 5]
    tohumla(db)
    assert sayilar(db) == [2, 4, 6, 5]


def test_tohum_personel_giris_yapabilir(istemci, db):
    tohumla(db)
    yanit = istemci.post("/auth/token", data={"username": "personel@restoran.com", "password": "personel123"})
    token = yanit.json()["access_token"]
    assert istemci.get("/auth/ben", headers={"Authorization": f"Bearer {token}"}).json()["rol"] == "personel"
