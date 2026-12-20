"""Demo verisi. Çalıştır: cd sunucu && python -m app.tohum  (iki kez çalıştırmak güvenli)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.guvenlik import sifre_hashle
from app.modeller import Kategori, Kullanici, Masa, Urun
from app.veritabani import Base, SessionLocal, engine

# Yalnız yerel geliştirme / demo hesapları; gerçek gizli bilgi değildir.
KULLANICILAR = [
    ("Restoran Personeli", "personel@restoran.com", "personel123", "personel"),
    ("Demo Müşteri", "musteri@restoran.com", "musteri123", "musteri"),
]

KATEGORILER = ["Çorbalar", "Ana Yemekler", "Tatlılar", "İçecekler"]  # liste sırası = menü sırası

URUNLER = [  # (ad, fiyat_kurus, kategori, aciklama)
    ("Mercimek Çorbası", 8500, "Çorbalar", "Kırmızı mercimek, limon ile"),
    ("Margherita Pizza", 28000, "Ana Yemekler", "Domates sos, mozzarella, fesleğen"),
    ("Lahmacun", 9000, "Ana Yemekler", "İnce hamur, kıymalı harç"),
    ("Adana Kebap", 32000, "Ana Yemekler", "Acılı zırh kıyması, lavaş ve közlenmiş biber"),
    ("Künefe", 15000, "Tatlılar", "Hatay peyniri, şerbet, antep fıstığı"),
    ("Ayran", 3500, "İçecekler", "300 ml"),
]

MASALAR = [(1, 2), (2, 2), (3, 4), (4, 4), (5, 6)]  # (numara, kapasite)


def tohumla(db: Session) -> None:
    # Her kayıt, ayırt edici alanıyla (e-posta, ad, numara) varsa atlanır: veri çoğalmaz.
    for ad, eposta, sifre, rol in KULLANICILAR:
        if db.scalar(select(Kullanici).where(Kullanici.eposta == eposta)) is None:
            db.add(Kullanici(ad=ad, eposta=eposta, sifre_hash=sifre_hashle(sifre), rol=rol))

    for sira, ad in enumerate(KATEGORILER):
        if db.scalar(select(Kategori).where(Kategori.ad == ad)) is None:
            db.add(Kategori(ad=ad, sira=sira))
    db.flush()  # ürünler kategori id'sine ihtiyaç duyar; flush id'leri commit'siz üretir

    for ad, fiyat_kurus, kategori_adi, aciklama in URUNLER:
        if db.scalar(select(Urun).where(Urun.ad == ad)) is None:
            kategori = db.scalar(select(Kategori).where(Kategori.ad == kategori_adi))
            db.add(Urun(ad=ad, fiyat_kurus=fiyat_kurus, kategori=kategori, aciklama=aciklama))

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
