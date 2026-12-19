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


# OAuth2 standardı alan adlarını access_token / token_type olarak sabitler; camelCase'e çevrilmez.
class TokenCikti(BaseModel):
    access_token: str
    token_type: str = "bearer"
