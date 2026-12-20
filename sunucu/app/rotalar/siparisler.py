from typing import Annotated

from fastapi import APIRouter, Query, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.bagimliliklar import AktifKullanici, DbOturum
from app.modeller import Siparis
from app.semalar import DurumGirdi, KalemCikti, KalemGirdi, SiparisCikti, SiparisGirdi
from app.servisler import siparis_servisi

router = APIRouter(prefix="/siparisler", tags=["siparisler"])


@router.post("", response_model=SiparisCikti, status_code=status.HTTP_201_CREATED)
def siparis_olustur(girdi: SiparisGirdi, db: DbOturum, kullanici: AktifKullanici):
    siparis = siparis_servisi.taslak_olustur(db, girdi, kullanici)
    return SiparisCikti.model_validate(siparis, from_attributes=True)


@router.get("", response_model=list[SiparisCikti])
def siparisleri_listele(
    db: DbOturum,
    kullanici: AktifKullanici,
    sayfa: Annotated[int, Query(ge=1)] = 1,
    boyut: Annotated[int, Query(ge=1, le=100)] = 20,
    aktif: bool = False,
):
    # selectinload: kalemleri tek ek sorguda getirir (her sipariş için ayrı sorgu atılmaz).
    sorgu = select(Siparis).options(selectinload(Siparis.kalemler))
    if kullanici.rol != "personel":
        sorgu = sorgu.where(Siparis.kullanici_id == kullanici.id)
    if aktif:
        # Aktif = geçiş tablosunda sonraki adımı olan durumlar (alindi, hazirlaniyor, hazir).
        # Mutfakta önce gelen önce hazırlanır: en eskiden yeniye.
        sorgu = sorgu.where(Siparis.durum.in_(list(siparis_servisi.GECISLER))).order_by(Siparis.id)
    else:
        sorgu = sorgu.order_by(Siparis.id.desc())  # geçmiş: en yeni üstte
    sorgu = sorgu.offset((sayfa - 1) * boyut).limit(boyut)
    return [SiparisCikti.model_validate(s, from_attributes=True) for s in db.scalars(sorgu)]


@router.get("/{siparis_id}", response_model=SiparisCikti)
def siparis_detay(siparis_id: int, db: DbOturum, kullanici: AktifKullanici):
    siparis = siparis_servisi.siparis_getir(db, siparis_id, kullanici)
    return SiparisCikti.model_validate(siparis, from_attributes=True)


@router.post("/{siparis_id}/kalemler", response_model=KalemCikti, status_code=status.HTTP_201_CREATED)
def kalem_ekle(siparis_id: int, girdi: KalemGirdi, db: DbOturum, kullanici: AktifKullanici):
    siparis = siparis_servisi.siparis_getir(db, siparis_id, kullanici)  # 404, başkasının siparişi 403
    kalem = siparis_servisi.kalem_ekle(db, siparis, girdi, kullanici)
    return KalemCikti.model_validate(kalem, from_attributes=True)


@router.post("/{siparis_id}/onayla", response_model=SiparisCikti)
def siparis_onayla(siparis_id: int, db: DbOturum, kullanici: AktifKullanici):
    siparis = siparis_servisi.siparis_getir(db, siparis_id, kullanici)
    siparis = siparis_servisi.onayla(db, siparis, kullanici)
    return SiparisCikti.model_validate(siparis, from_attributes=True)


@router.patch("/{siparis_id}/durum", response_model=SiparisCikti)
def siparis_durum(siparis_id: int, girdi: DurumGirdi, db: DbOturum, kullanici: AktifKullanici):
    siparis = siparis_servisi.siparis_getir(db, siparis_id, kullanici)
    siparis = siparis_servisi.durum_degistir(db, siparis, girdi.durum, kullanici)
    return SiparisCikti.model_validate(siparis, from_attributes=True)
