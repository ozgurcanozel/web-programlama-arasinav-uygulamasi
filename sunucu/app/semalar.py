from datetime import date, datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """JSON'da camelCase, Python'da snake_case. populate_by_name: snake_case adla da doldurulabilir."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


# --- Kullanıcı ---

class KullaniciGirdi(CamelModel):
    ad: str = Field(min_length=1, max_length=100)
    eposta: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=255)
    sifre: str = Field(min_length=6)

    @field_validator("sifre")
    @classmethod
    def bcrypt_siniri(cls, deger: str) -> str:
        # bcrypt yalnız ilk 72 BAYTI kullanır, fazlasında hata verir; Türkçe harfler 2 bayttır.
        if len(deger.encode()) > 72:
            raise ValueError("Şifre en fazla 72 bayt olabilir")
        return deger


class KullaniciCikti(CamelModel):
    id: int
    ad: str
    eposta: str
    rol: str


# --- Ürün ---

class UrunGirdi(CamelModel):
    kategori_id: int
    ad: str = Field(min_length=1, max_length=100)
    aciklama: str = Field("", max_length=300)
    fiyat_kurus: int = Field(gt=0)


class UrunGuncelle(CamelModel):
    # Hepsi opsiyonel: PATCH'te yalnız gönderilen alanlar değişir.
    ad: str | None = Field(None, min_length=1, max_length=100)
    fiyat_kurus: int | None = Field(None, gt=0)
    aktif: bool | None = None


class UrunCikti(CamelModel):
    id: int
    kategori_id: int
    ad: str
    aciklama: str
    fiyat_kurus: int
    aktif: bool


class KategoriCikti(CamelModel):
    # GET /menu: kategoriler ve içlerindeki ürünler iç içe, tek istekte.
    id: int
    ad: str
    urunler: list[UrunCikti]


# --- Masa ---

class MasaGirdi(CamelModel):
    numara: int = Field(gt=0)
    kapasite: int = Field(ge=1, le=20)


class MasaCikti(CamelModel):
    id: int
    numara: int
    kapasite: int


# --- Sipariş ---

class KalemGirdi(CamelModel):
    # Fiyat alanı bilinçli olarak YOK: istemci fiyat belirleyemez, gönderirse yok sayılır.
    urun_id: int
    adet: int = Field(ge=1, le=50)


class SiparisGirdi(CamelModel):
    # Boş liste = boş taslak (Z3: kalemler sonra tek tek eklenir). Dolu liste = tek istekte sipariş (E4).
    kalemler: list[KalemGirdi] = []


class KalemCikti(CamelModel):
    id: int
    urun_id: int
    adet: int
    birim_fiyat_kurus: int | None


class SiparisCikti(CamelModel):
    id: int
    kullanici_id: int
    durum: str
    toplam_kurus: int | None
    olusturma_zamani: datetime
    kalemler: list[KalemCikti]

    @field_validator("olusturma_zamani")
    @classmethod
    def utc_isaretle(cls, deger: datetime) -> datetime:
        # SQLite saat dilimini saklamaz; UTC yazdık, UTC olarak işaretle ki tarayıcı yerel saate doğru çevirsin.
        return deger.replace(tzinfo=timezone.utc) if deger.tzinfo is None else deger


class DurumGirdi(CamelModel):
    # "alindi" yok: taslak → alindi yalnız /onayla ile (fiyat hesabı orada).
    durum: Literal["hazirlaniyor", "hazir", "teslim", "iptal"]


# --- Rezervasyon ---

# Sabit dilimler: serbest saat olsaydı "19:00" ile "19:30" çakışma sayılmazdı.
SaatDilimi = Literal["12:00", "13:30", "19:00", "20:30"]


class RezervasyonGirdi(CamelModel):
    masa_id: int
    tarih: date  # geçmiş tarih denetimi serviste (404'ten sonra, iş kuralı olarak)
    saat_dilimi: SaatDilimi
    kisi_sayisi: int = Field(ge=1, le=20)  # kapasite denetimi serviste (masaya bağlı iş kuralı)


class RezervasyonCikti(CamelModel):
    id: int
    kullanici_id: int
    masa_id: int
    tarih: date
    saat_dilimi: str
    kisi_sayisi: int
    durum: str


# OAuth2 standardı alan adlarını access_token / token_type olarak sabitler; camelCase'e çevrilmez.
class TokenCikti(BaseModel):
    access_token: str
    token_type: str = "bearer"
