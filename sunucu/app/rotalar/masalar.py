from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app.bagimliliklar import DbOturum, Personel
from app.modeller import Masa
from app.semalar import MasaCikti, MasaGirdi, SaatDilimi
from app.servisler import rezervasyon_servisi

router = APIRouter(prefix="/masalar", tags=["masalar"])


@router.get("", response_model=list[MasaCikti])
def masalari_listele(db: DbOturum):
    masalar = db.scalars(select(Masa).order_by(Masa.numara))
    return [MasaCikti.model_validate(m, from_attributes=True) for m in masalar]


@router.get("/musait", response_model=list[MasaCikti])
def musait_masalar(
    db: DbOturum,
    tarih: date,
    # Sorgu parametreleri alias_generator'dan geçmez; camelCase adı elle veriyoruz.
    saat_dilimi: Annotated[SaatDilimi, Query(alias="saatDilimi")],
    kisi: Annotated[int, Query(ge=1, le=20)],
):
    masalar = rezervasyon_servisi.musait_masalar(db, tarih, saat_dilimi, kisi)
    return [MasaCikti.model_validate(m, from_attributes=True) for m in masalar]


@router.post("", response_model=MasaCikti, status_code=status.HTTP_201_CREATED)
def masa_ekle(girdi: MasaGirdi, db: DbOturum, _: Personel):
    if db.scalar(select(Masa).where(Masa.numara == girdi.numara)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Bu numarada masa zaten var")

    masa = Masa(**girdi.model_dump())
    db.add(masa)
    db.commit()
    db.refresh(masa)
    return MasaCikti.model_validate(masa, from_attributes=True)
