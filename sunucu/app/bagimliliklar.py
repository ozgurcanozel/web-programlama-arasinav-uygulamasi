from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.guvenlik import token_coz
from app.modeller import Kullanici
from app.veritabani import get_db

# Authorization: Bearer <token> başlığını okur; başlık yoksa kendisi 401 döner.
oauth2_semasi = OAuth2PasswordBearer(tokenUrl="/auth/token")

DbOturum = Annotated[Session, Depends(get_db)]


def aktif_kullanici(token: Annotated[str, Depends(oauth2_semasi)], db: DbOturum) -> Kullanici:
    kullanici_id = token_coz(token)
    kullanici = db.get(Kullanici, kullanici_id) if kullanici_id is not None else None
    if kullanici is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz veya süresi dolmuş token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return kullanici


AktifKullanici = Annotated[Kullanici, Depends(aktif_kullanici)]


def personel_gerekli(kullanici: AktifKullanici) -> Kullanici:
    # Önce aktif_kullanici çalışır (401), sonra rol bakılır (403): denetim sırası korunur.
    if kullanici.rol != "personel":
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Bu işlem için personel yetkisi gerekir")
    return kullanici


Personel = Annotated[Kullanici, Depends(personel_gerekli)]
