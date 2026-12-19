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


def rezervasyon_olustur(db: Session, girdi: RezervasyonGirdi, kullanici: Kullanici) -> Rezervasyon:
    if db.get(Masa, girdi.masa_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Masa bulunamadı")
    if girdi.tarih < date.today():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Geçmiş tarihe rezervasyon yapılamaz")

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
