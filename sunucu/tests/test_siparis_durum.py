import pytest

from app.modeller import Urun


@pytest.fixture
def urun_id(db, kategori):
    urun = Urun(ad="Pizza", fiyat_kurus=25000, kategori=kategori)
    db.add(urun)
    db.commit()
    return urun.id


def siparis_ac(istemci, baslik, urun_id, onayla=True) -> int:
    siparis_id = istemci.post("/siparisler", json={"kalemler": [{"urunId": urun_id, "adet": 1}]}, headers=baslik).json()["id"]
    if onayla:
        istemci.post(f"/siparisler/{siparis_id}/onayla", headers=baslik)
    return siparis_id


def durum(istemci, siparis_id, yeni, baslik):
    return istemci.patch(f"/siparisler/{siparis_id}/durum", json={"durum": yeni}, headers=baslik)


def test_mutlu_yol_teslime_kadar(istemci, musteri_basligi, personel_basligi, urun_id):
    siparis_id = siparis_ac(istemci, musteri_basligi, urun_id)
    for yeni in ("hazirlaniyor", "hazir", "teslim"):
        yanit = durum(istemci, siparis_id, yeni, personel_basligi)
        assert yanit.status_code == 200
        assert yanit.json()["durum"] == yeni


def test_musteri_alindi_iken_iptal_eder(istemci, musteri_basligi, urun_id):
    siparis_id = siparis_ac(istemci, musteri_basligi, urun_id)
    assert durum(istemci, siparis_id, "iptal", musteri_basligi).json()["durum"] == "iptal"


def test_musteri_hazirlaniyor_yapamaz_403(istemci, musteri_basligi, urun_id):
    siparis_id = siparis_ac(istemci, musteri_basligi, urun_id)
    assert durum(istemci, siparis_id, "hazirlaniyor", musteri_basligi).status_code == 403


def test_gecersiz_gecisler_409(istemci, musteri_basligi, personel_basligi, urun_id):
    # hazirlaniyor → iptal
    siparis_id = siparis_ac(istemci, musteri_basligi, urun_id)
    durum(istemci, siparis_id, "hazirlaniyor", personel_basligi)
    assert durum(istemci, siparis_id, "iptal", musteri_basligi).status_code == 409

    # taslak → hazirlaniyor (onaysız sipariş mutfağa gidemez)
    taslak_id = siparis_ac(istemci, musteri_basligi, urun_id, onayla=False)
    assert durum(istemci, taslak_id, "hazirlaniyor", personel_basligi).status_code == 409

    # teslim son durumdur
    for yeni in ("hazir", "teslim"):
        durum(istemci, siparis_id, yeni, personel_basligi)
    assert durum(istemci, siparis_id, "iptal", personel_basligi).status_code == 409


def test_tanimsiz_durum_422(istemci, musteri_basligi, personel_basligi, urun_id):
    siparis_id = siparis_ac(istemci, musteri_basligi, urun_id)
    assert durum(istemci, siparis_id, "uctu", personel_basligi).status_code == 422
    assert durum(istemci, siparis_id, "alindi", personel_basligi).status_code == 422


def test_yetki_sirasi(istemci, musteri_basligi, baska_musteri_basligi, personel_basligi, urun_id):
    siparis_id = siparis_ac(istemci, musteri_basligi, urun_id)
    assert durum(istemci, siparis_id, "iptal", {}).status_code == 401
    assert durum(istemci, siparis_id, "iptal", baska_musteri_basligi).status_code == 403
    assert durum(istemci, 999, "iptal", personel_basligi).status_code == 404
