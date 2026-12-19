PIZZA = {"ad": "Pizza", "fiyatKurus": 25000}


def test_urun_ekle_yetki_sirasi(istemci, musteri_basligi, personel_basligi):
    assert istemci.post("/urunler", json=PIZZA).status_code == 401
    assert istemci.post("/urunler", json=PIZZA, headers=musteri_basligi).status_code == 403
    yanit = istemci.post("/urunler", json=PIZZA, headers=personel_basligi)
    assert yanit.status_code == 201
    assert yanit.json() == {"id": 1, "ad": "Pizza", "fiyatKurus": 25000, "aktif": True}


def test_gecersiz_fiyat_422(istemci, personel_basligi):
    yanit = istemci.post("/urunler", json={"ad": "Bedava", "fiyatKurus": -5}, headers=personel_basligi)
    assert yanit.status_code == 422


def test_pasif_urun_listede_gorunmez(istemci, personel_basligi):
    istemci.post("/urunler", json=PIZZA, headers=personel_basligi)
    istemci.post("/urunler", json={"ad": "Ayran", "fiyatKurus": 3000}, headers=personel_basligi)
    istemci.patch("/urunler/1", json={"aktif": False}, headers=personel_basligi)

    adlar = [u["ad"] for u in istemci.get("/urunler").json()]  # tokensiz: herkese açık
    assert adlar == ["Ayran"]


def test_patch_yalniz_gonderilen_alani_degistirir(istemci, personel_basligi):
    istemci.post("/urunler", json=PIZZA, headers=personel_basligi)
    yanit = istemci.patch("/urunler/1", json={"fiyatKurus": 27500, "ad": None}, headers=personel_basligi)
    assert yanit.status_code == 200
    assert yanit.json()["fiyatKurus"] == 27500
    assert yanit.json()["ad"] == "Pizza"  # null yok sayıldı


def test_patch_yetki_ve_404(istemci, musteri_basligi, personel_basligi):
    assert istemci.patch("/urunler/99", json={"aktif": False}, headers=musteri_basligi).status_code == 403
    assert istemci.patch("/urunler/99", json={"aktif": False}, headers=personel_basligi).status_code == 404


def test_tum_urunler_yalniz_personel_pasifler_dahil(istemci, musteri_basligi, personel_basligi):
    istemci.post("/urunler", json=PIZZA, headers=personel_basligi)
    istemci.patch("/urunler/1", json={"aktif": False}, headers=personel_basligi)

    assert istemci.get("/urunler/tumu").status_code == 401
    assert istemci.get("/urunler/tumu", headers=musteri_basligi).status_code == 403
    yanit = istemci.get("/urunler/tumu", headers=personel_basligi)
    assert yanit.status_code == 200
    assert [(u["ad"], u["aktif"]) for u in yanit.json()] == [("Pizza", False)]
