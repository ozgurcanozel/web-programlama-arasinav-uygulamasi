from datetime import date, datetime, timezone

from sqlalchemy import ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani import Base


class Kullanici(Base):
    __tablename__ = "kullanici"

    id: Mapped[int] = mapped_column(primary_key=True)
    ad: Mapped[str] = mapped_column(String(100))
    eposta: Mapped[str] = mapped_column(String(255), unique=True)
    sifre_hash: Mapped[str] = mapped_column(String(100))
    rol: Mapped[str] = mapped_column(String(20), default="musteri")  # musteri | personel


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(primary_key=True)
    ad: Mapped[str] = mapped_column(String(50), unique=True)
    sira: Mapped[int] = mapped_column(default=0)  # menüde gösterim sırası

    urunler: Mapped[list["Urun"]] = relationship(back_populates="kategori", order_by="Urun.ad")


class Urun(Base):
    __tablename__ = "urun"

    id: Mapped[int] = mapped_column(primary_key=True)
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id"))
    ad: Mapped[str] = mapped_column(String(100))
    aciklama: Mapped[str] = mapped_column(String(300), default="")
    fiyat_kurus: Mapped[int]
    aktif: Mapped[bool] = mapped_column(default=True)  # False = tükendi: menüde soluk, sepete eklenemez

    kategori: Mapped[Kategori] = relationship(back_populates="urunler")


class Masa(Base):
    __tablename__ = "masa"

    id: Mapped[int] = mapped_column(primary_key=True)
    numara: Mapped[int] = mapped_column(unique=True)
    kapasite: Mapped[int]


class Rezervasyon(Base):
    __tablename__ = "rezervasyon"

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanici.id"))
    masa_id: Mapped[int] = mapped_column(ForeignKey("masa.id"))
    tarih: Mapped[date]
    saat_dilimi: Mapped[str] = mapped_column(String(5))  # "19:00"
    kisi_sayisi: Mapped[int]
    durum: Mapped[str] = mapped_column(String(10), default="aktif")  # aktif | iptal

    # Kısmi unique index: aynı masa + tarih + dilim için en fazla bir AKTİF satır.
    # İptal edilenler sayılmaz, böylece iptal edilen dilim yeniden alınabilir.
    __table_args__ = (
        Index(
            "tek_aktif_rezervasyon",
            "masa_id", "tarih", "saat_dilimi",
            unique=True,
            sqlite_where=text("durum = 'aktif'"),
        ),
    )


class Siparis(Base):
    __tablename__ = "siparis"

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanici.id"))
    durum: Mapped[str] = mapped_column(String(20), default="taslak")
    toplam_kurus: Mapped[int | None]  # onayda sunucu hesaplar
    olusturma_zamani: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))

    kalemler: Mapped[list["Kalem"]] = relationship(back_populates="siparis", cascade="all, delete-orphan")


class Kalem(Base):
    __tablename__ = "kalem"

    id: Mapped[int] = mapped_column(primary_key=True)
    siparis_id: Mapped[int] = mapped_column(ForeignKey("siparis.id"))
    urun_id: Mapped[int] = mapped_column(ForeignKey("urun.id"))
    adet: Mapped[int]
    birim_fiyat_kurus: Mapped[int | None]  # onay anında üründen kopyalanır

    siparis: Mapped[Siparis] = relationship(back_populates="kalemler")
    urun: Mapped[Urun] = relationship()
