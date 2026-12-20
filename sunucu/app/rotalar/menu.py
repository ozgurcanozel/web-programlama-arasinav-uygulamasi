from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.bagimliliklar import DbOturum
from app.modeller import Kategori
from app.semalar import KategoriCikti

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get("", response_model=list[KategoriCikti])
def menu(db: DbOturum):
    # Tükenmiş ürünler de gelir (aktif=False): menüde soluk gösterilir, gizlenmez.
    sorgu = select(Kategori).options(selectinload(Kategori.urunler)).order_by(Kategori.sira, Kategori.ad)
    return [KategoriCikti.model_validate(k, from_attributes=True) for k in db.scalars(sorgu)]
