from datetime import date

from fastapi import APIRouter, status
from sqlalchemy import select

from app.bagimliliklar import AktifKullanici, DbOturum
from app.modeller import Rezervasyon
from app.semalar import RezervasyonCikti, RezervasyonGirdi
from app.servisler import rezervasyon_servisi

router = APIRouter(prefix="/rezervasyonlar", tags=["rezervasyonlar"])


@router.post("", response_model=RezervasyonCikti, status_code=status.HTTP_201_CREATED)
def rezervasyon_olustur(girdi: RezervasyonGirdi, db: DbOturum, kullanici: AktifKullanici):
    rezervasyon = rezervasyon_servisi.rezervasyon_olustur(db, girdi, kullanici)
    return RezervasyonCikti.model_validate(rezervasyon, from_attributes=True)


@router.get("", response_model=list[RezervasyonCikti])
def rezervasyonlari_listele(db: DbOturum, kullanici: AktifKullanici, tarih: date | None = None):
    sorgu = select(Rezervasyon).order_by(Rezervasyon.tarih, Rezervasyon.saat_dilimi)
    if kullanici.rol != "personel":
        sorgu = sorgu.where(Rezervasyon.kullanici_id == kullanici.id)
    if tarih is not None:  # personel paneli: "günün rezervasyonları"
        sorgu = sorgu.where(Rezervasyon.tarih == tarih)
    return [RezervasyonCikti.model_validate(r, from_attributes=True) for r in db.scalars(sorgu)]


@router.post("/{rezervasyon_id}/iptal", response_model=RezervasyonCikti)
def rezervasyon_iptal(rezervasyon_id: int, db: DbOturum, kullanici: AktifKullanici):
    rezervasyon = rezervasyon_servisi.iptal_et(db, rezervasyon_id, kullanici)
    return RezervasyonCikti.model_validate(rezervasyon, from_attributes=True)
