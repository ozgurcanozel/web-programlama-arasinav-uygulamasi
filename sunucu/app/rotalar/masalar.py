from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.bagimliliklar import DbOturum, Personel
from app.modeller import Masa
from app.semalar import MasaCikti, MasaGirdi

router = APIRouter(prefix="/masalar", tags=["masalar"])


@router.get("", response_model=list[MasaCikti])
def masalari_listele(db: DbOturum):
    masalar = db.scalars(select(Masa).order_by(Masa.numara))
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
