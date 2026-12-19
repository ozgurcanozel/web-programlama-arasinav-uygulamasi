from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.ayarlar import ayarlar


def sifre_hashle(sifre: str) -> str:
    # gensalt her seferinde rastgele tuz üretir; aynı şifre farklı hash verir.
    return bcrypt.hashpw(sifre.encode(), bcrypt.gensalt()).decode()


def sifre_dogrula(sifre: str, sifre_hash: str) -> bool:
    return bcrypt.checkpw(sifre.encode(), sifre_hash.encode())


def token_olustur(kullanici_id: int) -> str:
    bitis = datetime.now(timezone.utc) + timedelta(minutes=ayarlar.token_sure_dakika)
    # PyJWT "sub" alanının string olmasını şart koşar.
    veri = {"sub": str(kullanici_id), "exp": bitis}
    return jwt.encode(veri, ayarlar.secret_key, algorithm=ayarlar.jwt_algoritma)


def token_coz(token: str) -> int | None:
    """Geçerliyse kullanıcı id'sini, değilse (bozuk, süresi dolmuş, imza yanlış) None döner."""
    try:
        veri = jwt.decode(token, ayarlar.secret_key, algorithms=[ayarlar.jwt_algoritma])
        return int(veri["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
