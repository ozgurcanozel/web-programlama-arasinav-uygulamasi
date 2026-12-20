from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.modeller import Kalem, Kullanici, Siparis, Urun
from app.semalar import KalemGirdi, SiparisGirdi


def taslak_olustur(db: Session, girdi: SiparisGirdi, kullanici: Kullanici) -> Siparis:
    urun_idleri = {k.urun_id for k in girdi.kalemler}
    urunler = {u.id: u for u in db.scalars(select(Urun).where(Urun.id.in_(urun_idleri)))}

    for urun_id in urun_idleri:
        urun = urunler.get(urun_id)
        if urun is None or not urun.aktif:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=f"Ürün {urun_id} siparişe eklenemez")

    # Birim fiyat burada YAZILMAZ: onay anına kadar None kalır.
    siparis = Siparis(
        kullanici_id=kullanici.id,
        kalemler=[Kalem(urun_id=k.urun_id, adet=k.adet) for k in girdi.kalemler],
    )
    db.add(siparis)
    db.commit()
    db.refresh(siparis)
    return siparis


def siparis_getir(db: Session, siparis_id: int, kullanici: Kullanici) -> Siparis:
    siparis = db.get(Siparis, siparis_id)
    if siparis is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Sipariş bulunamadı")
    if kullanici.rol != "personel" and siparis.kullanici_id != kullanici.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Bu sipariş size ait değil")
    return siparis


def kalem_ekle(db: Session, siparis: Siparis, girdi: KalemGirdi, kullanici: Kullanici) -> Kalem:
    # Personel siparişi görebilir (siparis_getir) ama taslağa yalnız sahibi yazar.
    if siparis.kullanici_id != kullanici.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Taslağa yalnız sahibi kalem ekleyebilir")
    if siparis.durum != "taslak":
        raise HTTPException(status.HTTP_409_CONFLICT, detail=f"'{siparis.durum}' durumundaki siparişe kalem eklenemez")
    urun = db.get(Urun, girdi.urun_id)
    if urun is None or not urun.aktif:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=f"Ürün {girdi.urun_id} siparişe eklenemez")

    kalem = Kalem(urun_id=girdi.urun_id, adet=girdi.adet)  # birim fiyat onaya kadar None
    siparis.kalemler.append(kalem)
    db.commit()
    db.refresh(kalem)
    return kalem


def onayla(db: Session, siparis: Siparis, kullanici: Kullanici) -> Siparis:
    if siparis.kullanici_id != kullanici.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Siparişi yalnız sahibi onaylayabilir")
    if siparis.durum != "taslak":
        raise HTTPException(status.HTTP_409_CONFLICT, detail=f"'{siparis.durum}' durumundaki sipariş onaylanamaz")
    if not siparis.kalemler:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Kalemsiz sipariş onaylanamaz")
    if any(not kalem.urun.aktif for kalem in siparis.kalemler):
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Siparişte artık satışta olmayan ürün var")

    try:
        toplam = 0
        for kalem in siparis.kalemler:
            kalem.birim_fiyat_kurus = kalem.urun.fiyat_kurus  # fiyat bu anda dondurulur
            toplam += kalem.adet * kalem.birim_fiyat_kurus
        siparis.toplam_kurus = toplam
        siparis.durum = "alindi"
        db.commit()  # fiyatlar, toplam ve durum: hepsi tek commit'te
    except SQLAlchemyError:
        db.rollback()  # yarım kalan hiçbir değişiklik DB'ye yazılmaz
        raise

    db.refresh(siparis)
    return siparis


# Durum makinesi: hangi durumdan hangilerine geçilebilir. Burada olmayan her geçiş 409.
GECISLER: dict[str, set[str]] = {
    "alindi": {"hazirlaniyor", "iptal"},
    "hazirlaniyor": {"hazir"},
    "hazir": {"teslim"},
}


def durum_degistir(db: Session, siparis: Siparis, yeni_durum: str, kullanici: Kullanici) -> Siparis:
    # Yetki (403): müşteri yalnız iptal edebilir; sahipliği siparis_getir zaten denetledi.
    if kullanici.rol != "personel" and yeni_durum != "iptal":
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Bu durum değişikliğini yalnız personel yapabilir")

    # İş kuralı (409): geçiş tabloda var mı?
    if yeni_durum not in GECISLER.get(siparis.durum, set()):
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail=f"'{siparis.durum}' → '{yeni_durum}' geçişi yapılamaz"
        )

    siparis.durum = yeni_durum
    db.commit()
    db.refresh(siparis)
    return siparis
