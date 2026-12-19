"""Demo verisi. Çalıştır: cd sunucu && python -m app.tohum  (iki kez çalıştırmak güvenli)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.guvenlik import sifre_hashle
from app.modeller import Kullanici, Masa, Urun
from app.veritabani import Base, SessionLocal, engine

# Yalnız yerel geliştirme / demo hesapları; gerçek gizli bilgi değildir.
KULLANICILAR = [
    ("Restoran Personeli", "personel@restoran.com", "personel123", "personel"),
    ("Demo Müşteri", "musteri@restoran.com", "musteri123", "musteri"),
]

URUNLER = [
    ("Margherita Pizza", 28000),
    ("Lahmacun", 9000),
    ("Adana Kebap", 32000),
    ("Mercimek Çorbası", 8500),
    ("Ayran", 3500),
    ("Künefe", 15000),
]

MASALAR = [(1, 2), (2, 2), (3, 4), (4, 4), (5, 6)]  # (numara, kapasite)


def tohumla(db: Session) -> None:
    # Her kayıt, ayırt edici alanıyla (e-posta, ad, numara) varsa atlanır: veri çoğalmaz.
    for ad, eposta, sifre, rol in KULLANICILAR:
        if db.scalar(select(Kullanici).where(Kullanici.eposta == eposta)) is None:
            db.add(Kullanici(ad=ad, eposta=eposta, sifre_hash=sifre_hashle(sifre), rol=rol))

    for ad, fiyat_kurus in URUNLER:
        if db.scalar(select(Urun).where(Urun.ad == ad)) is None:
            db.add(Urun(ad=ad, fiyat_kurus=fiyat_kurus))

    for numara, kapasite in MASALAR:
        if db.scalar(select(Masa).where(Masa.numara == numara)) is None:
            db.add(Masa(numara=numara, kapasite=kapasite))

    db.commit()


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        tohumla(db)
    print("Tohum verisi hazır. Giriş bilgileri:")
    for _, eposta, sifre, rol in KULLANICILAR:
        print(f"  {rol:9} {eposta} / {sifre}")
