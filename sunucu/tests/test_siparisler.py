import pytest
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from app.modeller import Kullanici, Siparis, Urun
from app.semalar import SiparisGirdi
from app.servisler import siparis_servisi


@pytest.fixture
def urunler(db, kategori):
    pizza = Urun(ad="Pizza", fiyat_kurus=25000, kategori=kategori)
    ayran = Urun(ad="Ayran", fiyat_kurus=3000, kategori=kategori)
    pasif = Urun(ad="Eski", fiyat_kurus=1000, aktif=False, kategori=kategori)
    db.add_all([pizza, ayran, pasif])
    db.commit()
    return pizza, ayran, pasif


def taslak(istemci, baslik, urunler):
    pizza, ayran, _ = urunler
    govde = {"kalemler": [
        {"urunId": pizza.id, "adet": 2, "birimFiyatKurus": 1},  # sahte fiyat yok sayılmalı
        {"urunId": ayran.id, "adet": 3},
    ]}
    return istemci.post("/siparisler", json=govde, headers=baslik)


def test_taslak_olusur_fiyat_yok(istemci, musteri_basligi, urunler):
    assert taslak(istemci, {}, urunler).status_code == 401
    yanit = taslak(istemci, musteri_basligi, urunler)
    assert yanit.status_code == 201
    govde = yanit.json()
    assert govde["durum"] == "taslak"
    assert govde["toplamKurus"] is None
    assert govde["olusturmaZamani"].endswith("Z")  # UTC işaretli; tarayıcı yerel saate doğru çevirir
    assert all(k["birimFiyatKurus"] is None for k in govde["kalemler"])


def test_taslak_gecersiz_urun_422(istemci, musteri_basligi, urunler):
    pasif = urunler[2]
    for urun_id in (pasif.id, 999):
        yanit = istemci.post("/siparisler", json={"kalemler": [{"urunId": urun_id, "adet": 1}]}, headers=musteri_basligi)
        assert yanit.status_code == 422


# --- Z3: üç adımlı sipariş (boş taslak → kalemler → onay) ---

def bos_taslak(istemci, baslik) -> int:
    yanit = istemci.post("/siparisler", json={}, headers=baslik)
    assert yanit.status_code == 201
    assert yanit.json()["kalemler"] == []
    return yanit.json()["id"]


def test_uc_adimli_siparis(istemci, musteri_basligi, urunler):
    pizza, ayran, _ = urunler
    siparis_id = bos_taslak(istemci, musteri_basligi)

    for urun, adet in ((pizza, 1), (ayran, 2)):
        yanit = istemci.post(
            f"/siparisler/{siparis_id}/kalemler",
            json={"urunId": urun.id, "adet": adet, "birimFiyatKurus": 1},  # sahte fiyat yok sayılmalı
            headers=musteri_basligi,
        )
        assert yanit.status_code == 201
        assert yanit.json()["birimFiyatKurus"] is None

    yanit = istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi)
    assert yanit.status_code == 200
    assert yanit.json()["toplamKurus"] == 25000 + 2 * 3000


def test_kalem_ekleme_yetki_ve_kurallar(istemci, musteri_basligi, baska_musteri_basligi, personel_basligi, urunler):
    pizza, _, pasif = urunler
    siparis_id = bos_taslak(istemci, musteri_basligi)
    yol = f"/siparisler/{siparis_id}/kalemler"
    govde = {"urunId": pizza.id, "adet": 1}

    assert istemci.post(yol, json=govde).status_code == 401
    assert istemci.post(yol, json=govde, headers=baska_musteri_basligi).status_code == 403
    assert istemci.post(yol, json=govde, headers=personel_basligi).status_code == 403  # görür ama yazamaz
    assert istemci.post("/siparisler/999/kalemler", json=govde, headers=musteri_basligi).status_code == 404
    assert istemci.post(yol, json={"urunId": pasif.id, "adet": 1}, headers=musteri_basligi).status_code == 422

    # Boş taslak onaylanamaz; onaylanmış siparişe kalem eklenemez.
    assert istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi).status_code == 409
    istemci.post(yol, json=govde, headers=musteri_basligi)
    istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi)
    assert istemci.post(yol, json=govde, headers=musteri_basligi).status_code == 409


def test_onay_toplami_sunucu_hesaplar_ve_fiyat_donar(istemci, musteri_basligi, personel_basligi, urunler):
    siparis_id = taslak(istemci, musteri_basligi, urunler).json()["id"]

    yanit = istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi)
    assert yanit.status_code == 200
    assert yanit.json()["durum"] == "alindi"
    assert yanit.json()["toplamKurus"] == 2 * 25000 + 3 * 3000

    # Onaydan sonra fiyat değişse de eski siparişin toplamı değişmez.
    istemci.patch(f"/urunler/{urunler[0].id}", json={"fiyatKurus": 99999}, headers=personel_basligi)
    assert istemci.get(f"/siparisler/{siparis_id}", headers=musteri_basligi).json()["toplamKurus"] == 59000


def test_ikinci_onay_409(istemci, musteri_basligi, urunler):
    siparis_id = taslak(istemci, musteri_basligi, urunler).json()["id"]
    istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi)
    assert istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi).status_code == 409


def test_onayda_pasiflesen_urun_409(istemci, musteri_basligi, personel_basligi, urunler):
    siparis_id = taslak(istemci, musteri_basligi, urunler).json()["id"]
    istemci.patch(f"/urunler/{urunler[1].id}", json={"aktif": False}, headers=personel_basligi)
    assert istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi).status_code == 409


def test_sahiplik_403_ve_yok_404(istemci, musteri_basligi, baska_musteri_basligi, personel_basligi, urunler):
    siparis_id = taslak(istemci, musteri_basligi, urunler).json()["id"]

    assert istemci.get(f"/siparisler/{siparis_id}", headers=baska_musteri_basligi).status_code == 403
    assert istemci.post(f"/siparisler/{siparis_id}/onayla", headers=baska_musteri_basligi).status_code == 403
    assert istemci.get(f"/siparisler/{siparis_id}", headers=personel_basligi).status_code == 200
    assert istemci.post(f"/siparisler/{siparis_id}/onayla", headers=personel_basligi).status_code == 403
    assert istemci.get("/siparisler/999", headers=musteri_basligi).status_code == 404


def test_liste_musteri_kendi_personel_hepsi(istemci, musteri_basligi, baska_musteri_basligi, personel_basligi, urunler):
    taslak(istemci, musteri_basligi, urunler)
    taslak(istemci, baska_musteri_basligi, urunler)
    assert len(istemci.get("/siparisler", headers=musteri_basligi).json()) == 1
    assert len(istemci.get("/siparisler", headers=personel_basligi).json()) == 2


def test_liste_sayfalama(istemci, musteri_basligi, urunler):
    idler = [taslak(istemci, musteri_basligi, urunler).json()["id"] for _ in range(5)]

    def sayfa(**sorgu):
        return [s["id"] for s in istemci.get("/siparisler", params=sorgu, headers=musteri_basligi).json()]

    assert sayfa(sayfa=1, boyut=2) == [idler[4], idler[3]]  # en yeni üstte
    assert sayfa(sayfa=3, boyut=2) == [idler[0]]
    assert sayfa(sayfa=4, boyut=2) == []
    assert istemci.get("/siparisler", params={"boyut": 0}, headers=musteri_basligi).status_code == 422
    assert istemci.get("/siparisler", params={"sayfa": 0}, headers=musteri_basligi).status_code == 422


def test_aktif_liste_mutfak_sirasi(istemci, musteri_basligi, personel_basligi, urunler):
    eski, taslakta, teslim, yeni = (taslak(istemci, musteri_basligi, urunler).json()["id"] for _ in range(4))
    for siparis_id in (eski, teslim, yeni):
        istemci.post(f"/siparisler/{siparis_id}/onayla", headers=musteri_basligi)
    for durum in ("hazirlaniyor", "hazir", "teslim"):
        istemci.patch(f"/siparisler/{teslim}/durum", json={"durum": durum}, headers=personel_basligi)

    yanit = istemci.get("/siparisler", params={"aktif": True}, headers=personel_basligi)
    assert [s["id"] for s in yanit.json()] == [eski, yeni]  # taslak ve teslim yok; en eski önce


def test_commit_hatasinda_rollback(db, musteri_basligi, urunler, monkeypatch):
    kullanici = db.scalar(select(Kullanici).where(Kullanici.rol == "musteri"))
    girdi = SiparisGirdi(kalemler=[{"urunId": urunler[0].id, "adet": 2}])
    siparis = siparis_servisi.taslak_olustur(db, girdi, kullanici)

    def bozuk_commit():
        raise OperationalError("COMMIT", {}, Exception("disk dolu"))

    monkeypatch.setattr(db, "commit", bozuk_commit)
    with pytest.raises(OperationalError):
        siparis_servisi.onayla(db, siparis, kullanici)

    # rollback oturumdaki nesneleri sona erdirir; okuma DB'deki gerçek değeri getirir.
    kayit = db.get(Siparis, siparis.id)
    assert kayit.durum == "taslak"
    assert kayit.toplam_kurus is None
    assert kayit.kalemler[0].birim_fiyat_kurus is None
