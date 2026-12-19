import jwt

from app.ayarlar import ayarlar

KAYIT = {"ad": "Ali", "eposta": "Ali@Ornek.com", "sifre": "gizli123"}


def kaydol_ve_token_al(istemci) -> str:
    istemci.post("/auth/kayit", json=KAYIT)
    yanit = istemci.post("/auth/token", data={"username": "ali@ornek.com", "password": "gizli123"})
    return yanit.json()["access_token"]


def test_kayit_201_hash_donmez_rol_musteri(istemci):
    yanit = istemci.post("/auth/kayit", json={**KAYIT, "rol": "personel"})
    assert yanit.status_code == 201
    govde = yanit.json()
    assert govde["eposta"] == "ali@ornek.com"
    assert govde["rol"] == "musteri"  # girdideki "rol" yok sayılır
    assert "sifreHash" not in govde and "sifre" not in govde


def test_ayni_eposta_409(istemci):
    istemci.post("/auth/kayit", json=KAYIT)
    yanit = istemci.post("/auth/kayit", json={**KAYIT, "eposta": "ali@ornek.com"})
    assert yanit.status_code == 409


def test_gecersiz_girdi_422(istemci):
    assert istemci.post("/auth/kayit", json={**KAYIT, "eposta": "eposta-degil"}).status_code == 422
    assert istemci.post("/auth/kayit", json={**KAYIT, "sifre": "123"}).status_code == 422
    assert istemci.post("/auth/kayit", json={**KAYIT, "sifre": "ş" * 40}).status_code == 422  # 80 bayt


def test_dogru_sifre_token_doner(istemci):
    token = kaydol_ve_token_al(istemci)
    assert token


def test_yanlis_sifre_ve_bilinmeyen_eposta_401(istemci):
    istemci.post("/auth/kayit", json=KAYIT)
    yanlis = istemci.post("/auth/token", data={"username": "ali@ornek.com", "password": "yanlis"})
    bilinmeyen = istemci.post("/auth/token", data={"username": "yok@ornek.com", "password": "gizli123"})
    assert yanlis.status_code == bilinmeyen.status_code == 401
    assert yanlis.json() == bilinmeyen.json()  # hangi e-postanın kayıtlı olduğu sızmaz


def test_ben_tokensiz_401(istemci):
    assert istemci.get("/auth/ben").status_code == 401


def test_ben_bozuk_ve_suresi_dolmus_token_401(istemci):
    assert istemci.get("/auth/ben", headers={"Authorization": "Bearer abc"}).status_code == 401
    eski = jwt.encode({"sub": "1", "exp": 0}, ayarlar.secret_key, algorithm=ayarlar.jwt_algoritma)
    assert istemci.get("/auth/ben", headers={"Authorization": f"Bearer {eski}"}).status_code == 401


def test_ben_tokenli_200(istemci):
    token = kaydol_ve_token_al(istemci)
    yanit = istemci.get("/auth/ben", headers={"Authorization": f"Bearer {token}"})
    assert yanit.status_code == 200
    assert yanit.json()["ad"] == "Ali"
