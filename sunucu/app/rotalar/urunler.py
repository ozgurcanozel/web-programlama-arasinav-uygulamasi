from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.bagimliliklar import DbOturum, Personel
from app.modeller import Urun
from app.semalar import UrunCikti, UrunGirdi, UrunGuncelle

router = APIRouter(prefix="/urunler", tags=["urunler"])


@router.get("", response_model=list[UrunCikti])
def urunleri_listele(db: DbOturum):
    urunler = db.scalars(select(Urun).where(Urun.aktif.is_(True)).order_by(Urun.ad))
    return [UrunCikti.model_validate(u, from_attributes=True) for u in urunler]


@router.get("/tumu", response_model=list[UrunCikti])
def tum_urunler(db: DbOturum, _: Personel):
    # Yönetim ekranı için: pasifler de gelir, yoksa personel onları yeniden aktif yapamazdı.
    urunler = db.scalars(select(Urun).order_by(Urun.ad))
    return [UrunCikti.model_validate(u, from_attributes=True) for u in urunler]


@router.post("", response_model=UrunCikti, status_code=status.HTTP_201_CREATED)
def urun_ekle(girdi: UrunGirdi, db: DbOturum, _: Personel):
    urun = Urun(**girdi.model_dump())
    db.add(urun)
    db.commit()
    db.refresh(urun)
    return UrunCikti.model_validate(urun, from_attributes=True)


@router.patch("/{urun_id}", response_model=UrunCikti)
def urun_guncelle(urun_id: int, girdi: UrunGuncelle, db: DbOturum, _: Personel):
    urun = db.get(Urun, urun_id)
    if urun is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Ürün bulunamadı")

    # exclude_unset: gönderilmeyen alanlar dokunulmaz.
    # exclude_none: hiçbir kolon boş olamaz, açıkça gönderilen null da yok sayılır.
    for alan, deger in girdi.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(urun, alan, deger)
    db.commit()
    db.refresh(urun)
    return UrunCikti.model_validate(urun, from_attributes=True)
