from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modeller import Kullanici, Masa, Rezervasyon
from app.semalar import RezervasyonGirdi

CAKISMA = "Bu masa bu tarih ve saat diliminde dolu"


def aktif_rezervasyon_var(db: Session, masa_id: int, tarih: date, saat_dilimi: str) -> bool:
    sorgu = select(Rezervasyon.id).where(
        Rezervasyon.masa_id == masa_id,
        Rezervasyon.tarih == tarih,
        Rezervasyon.saat_dilimi == saat_dilimi,
        Rezervasyon.durum == "aktif",
    )
    return db.scalar(sorgu) is not None


def gecmis_tarih_denetle(tarih: date) -> None:
    if tarih < date.today():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Geçmiş tarihe rezervasyon yapılamaz")


def musait_masalar(db: Session, tarih: date, saat_dilimi: str, kisi: int) -> list[Masa]:
    gecmis_tarih_denetle(tarih)
    # O dilimde aktif rezervasyonu olan masalar bir kümeye; kapasitesi yetenlerden bunlar elenir.
    dolu = set(db.scalars(select(Rezervasyon.masa_id).where(
        Rezervasyon.tarih == tarih,
        Rezervasyon.saat_dilimi == saat_dilimi,
        Rezervasyon.durum == "aktif",
    )))
    # Küçük masa önce: 2 kişiye 8 kişilik masa önerilmesin.
    adaylar = db.scalars(select(Masa).where(Masa.kapasite >= kisi).order_by(Masa.kapasite, Masa.numara))
    return [m for m in adaylar if m.id not in dolu]


def rezervasyon_olustur(db: Session, girdi: RezervasyonGirdi, kullanici: Kullanici) -> Rezervasyon:
    masa = db.get(Masa, girdi.masa_id)
    if masa is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Masa bulunamadı")
    gecmis_tarih_denetle(girdi.tarih)
    if girdi.kisi_sayisi > masa.kapasite:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=f"Masa {masa.numara} en çok {masa.kapasite} kişilik")

    # 1. katman: aynı transaction içinde, eklemeden hemen önce yeniden sorgula.
    if aktif_rezervasyon_var(db, girdi.masa_id, girdi.tarih, girdi.saat_dilimi):
        raise HTTPException(status.HTTP_409_CONFLICT, detail=CAKISMA)

    rezervasyon = Rezervasyon(kullanici_id=kullanici.id, **girdi.model_dump())
    db.add(rezervasyon)
    try:
        db.commit()
    except IntegrityError:
        # 2. katman: iki istek sorguyu aynı anda geçtiyse unique index ikinciyi durdurur.
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, detail=CAKISMA)

    db.refresh(rezervasyon)
    return rezervasyon


def iptal_et(db: Session, rezervasyon_id: int, kullanici: Kullanici) -> Rezervasyon:
    rezervasyon = db.get(Rezervasyon, rezervasyon_id)
    if rezervasyon is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Rezervasyon bulunamadı")
    if kullanici.rol != "personel" and rezervasyon.kullanici_id != kullanici.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Bu rezervasyon size ait değil")
    if rezervasyon.durum != "aktif":
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Rezervasyon zaten iptal edilmiş")

    rezervasyon.durum = "iptal"
    db.commit()
    db.refresh(rezervasyon)
    return rezervasyon
