from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.bagimliliklar import AktifKullanici, DbOturum
from app.guvenlik import sifre_dogrula, sifre_hashle, token_olustur
from app.modeller import Kullanici
from app.semalar import KullaniciCikti, KullaniciGirdi, TokenCikti

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/kayit", response_model=KullaniciCikti, status_code=status.HTTP_201_CREATED)
def kayit(girdi: KullaniciGirdi, db: DbOturum):
    eposta = girdi.eposta.lower()
    if db.scalar(select(Kullanici).where(Kullanici.eposta == eposta)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Bu e-posta zaten kayıtlı")

    # rol girdiden alınmaz: herkes müşteri olarak kaydolur.
    kullanici = Kullanici(ad=girdi.ad, eposta=eposta, sifre_hash=sifre_hashle(girdi.sifre), rol="musteri")
    db.add(kullanici)
    db.commit()
    db.refresh(kullanici)
    return KullaniciCikti.model_validate(kullanici, from_attributes=True)


@router.post("/token", response_model=TokenCikti)
def token(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbOturum):
    # OAuth2 alan adı "username"; biz e-postayı bu alanda bekliyoruz.
    kullanici = db.scalar(select(Kullanici).where(Kullanici.eposta == form.username.lower()))
    if kullanici is None or not sifre_dogrula(form.password, kullanici.sifre_hash):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            detail="E-posta veya şifre hatalı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenCikti(access_token=token_olustur(kullanici.id))


@router.get("/ben", response_model=KullaniciCikti)
def ben(kullanici: AktifKullanici):
    return KullaniciCikti.model_validate(kullanici, from_attributes=True)
