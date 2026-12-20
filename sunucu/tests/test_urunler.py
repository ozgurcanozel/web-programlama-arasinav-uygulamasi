import pytest

from app.modeller import Kategori


@pytest.fixture
def pizza(kategori):
    return {"kategoriId": kategori.id, "ad": "Pizza", "aciklama": "Mozzarella", "fiyatKurus": 25000}


def test_urun_ekle_yetki_sirasi(istemci, musteri_basligi, personel_basligi, pizza):
    assert istemci.post("/urunler", json=pizza).status_code == 401
    assert istemci.post("/urunler", json=pizza, headers=musteri_basligi).status_code == 403
    yanit = istemci.post("/urunler", json=pizza, headers=personel_basligi)
    assert yanit.status_code == 201
    assert yanit.json() == {"id": 1, **pizza, "aktif": True}


def test_gecersiz_fiyat_ve_kategori_422(istemci, personel_basligi, pizza):
    assert istemci.post("/urunler", json={**pizza, "fiyatKurus": -5}, headers=personel_basligi).status_code == 422
    yanit = istemci.post("/urunler", json={**pizza, "kategoriId": 999}, headers=personel_basligi)
    assert yanit.status_code == 422
    assert yanit.json()["detail"] == "Kategori bulunamadı"


def test_tukenmis_urun_listede_kalir(istemci, personel_basligi, pizza):
    istemci.post("/urunler", json=pizza, headers=personel_basligi)
    istemci.post("/urunler", json={**pizza, "ad": "Ayran"}, headers=personel_basligi)
    istemci.patch("/urunler/2", json={"aktif": False}, headers=personel_basligi)

    # Tokensiz: herkese açık. Tükenmiş ürün gizlenmez, aktif=False ile gelir.
    assert [(u["ad"], u["aktif"]) for u in istemci.get("/urunler").json()] == [("Ayran", False), ("Pizza", True)]


def test_menu_kategoriler_sirali_ve_ic_ice(istemci, db, personel_basligi, pizza):
    tatli = Kategori(ad="Tatlılar", sira=-1)  # "Genel"den önce gelmeli
    db.add(tatli)
    db.commit()
    istemci.post("/urunler", json=pizza, headers=personel_basligi)
    istemci.post("/urunler", json={**pizza, "kategoriId": tatli.id, "ad": "Künefe"}, headers=personel_basligi)

    menu = istemci.get("/menu").json()
    assert [k["ad"] for k in menu] == ["Tatlılar", "Genel"]
    assert [u["ad"] for u in menu[0]["urunler"]] == ["Künefe"]
    assert menu[1]["urunler"][0]["aciklama"] == "Mozzarella"


def test_patch_yalniz_gonderilen_alani_degistirir(istemci, personel_basligi, pizza):
    istemci.post("/urunler", json=pizza, headers=personel_basligi)
    yanit = istemci.patch("/urunler/1", json={"fiyatKurus": 27500, "ad": None}, headers=personel_basligi)
    assert yanit.status_code == 200
    assert yanit.json()["fiyatKurus"] == 27500
    assert yanit.json()["ad"] == "Pizza"  # null yok sayıldı


def test_patch_yetki_ve_404(istemci, musteri_basligi, personel_basligi):
    assert istemci.patch("/urunler/99", json={"aktif": False}, headers=musteri_basligi).status_code == 403
    assert istemci.patch("/urunler/99", json={"aktif": False}, headers=personel_basligi).status_code == 404
