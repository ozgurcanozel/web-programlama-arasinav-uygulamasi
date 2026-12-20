from datetime import date, timedelta

import pytest
from sqlalchemy.exc import IntegrityError

from app.modeller import Masa, Rezervasyon
from app.servisler import rezervasyon_servisi

YARIN = (date.today() + timedelta(days=1)).isoformat()


@pytest.fixture
def masalar(db):
    m1, m2 = Masa(numara=1, kapasite=4), Masa(numara=2, kapasite=2)
    db.add_all([m1, m2])
    db.commit()
    return m1.id, m2.id


def rezerve(istemci, baslik, masa_id, tarih=YARIN, saat="19:00", kisi=2):
    govde = {"masaId": masa_id, "tarih": tarih, "saatDilimi": saat, "kisiSayisi": kisi}
    return istemci.post("/rezervasyonlar", json=govde, headers=baslik)


def musait(istemci, tarih=YARIN, saat="19:00", kisi=2):
    return istemci.get("/masalar/musait", params={"tarih": tarih, "saatDilimi": saat, "kisi": kisi})


def test_musait_masalar_dolu_ve_kucuk_masayi_eler(istemci, musteri_basligi, masalar):
    buyuk, kucuk = masalar  # 4 ve 2 kişilik
    # Ziyaretçi de arayabilir (token yok); küçük masa önce gelir.
    assert [m["id"] for m in musait(istemci).json()] == [kucuk, buyuk]
    assert [m["id"] for m in musait(istemci, kisi=3).json()] == [buyuk]

    rezerve(istemci, musteri_basligi, kucuk)
    assert [m["id"] for m in musait(istemci).json()] == [buyuk]
    assert len(musait(istemci, saat="20:30").json()) == 2  # başka dilim etkilenmez


def test_musait_gecersiz_sorgu_422(istemci, masalar):
    dun = (date.today() - timedelta(days=1)).isoformat()
    assert musait(istemci, tarih=dun).status_code == 422
    assert musait(istemci, saat="19:30").status_code == 422
    assert musait(istemci, kisi=0).status_code == 422


def test_kapasite_asimi_422(istemci, musteri_basligi, masalar):
    yanit = rezerve(istemci, musteri_basligi, masalar[1], kisi=3)
    assert yanit.status_code == 422
    assert "2 kişilik" in yanit.json()["detail"]
    assert rezerve(istemci, musteri_basligi, masalar[1], kisi=2).json()["kisiSayisi"] == 2


def test_personel_tarihe_gore_suzer(istemci, musteri_basligi, personel_basligi, masalar):
    bugun = date.today().isoformat()
    rezerve(istemci, musteri_basligi, masalar[0], tarih=bugun)
    rezerve(istemci, musteri_basligi, masalar[0])  # yarın
    yanit = istemci.get("/rezervasyonlar", params={"tarih": bugun}, headers=personel_basligi)
    assert [r["tarih"] for r in yanit.json()] == [bugun]


def test_rezervasyon_201_ve_ayni_dilim_409(istemci, musteri_basligi, baska_musteri_basligi, masalar):
    assert rezerve(istemci, {}, masalar[0]).status_code == 401
    yanit = rezerve(istemci, musteri_basligi, masalar[0])
    assert yanit.status_code == 201
    assert yanit.json()["durum"] == "aktif"
    assert yanit.json()["saatDilimi"] == "19:00"

    assert rezerve(istemci, baska_musteri_basligi, masalar[0]).status_code == 409


def test_farkli_masa_veya_dilim_serbest(istemci, musteri_basligi, masalar):
    rezerve(istemci, musteri_basligi, masalar[0])
    assert rezerve(istemci, musteri_basligi, masalar[1]).status_code == 201
    assert rezerve(istemci, musteri_basligi, masalar[0], saat="20:30").status_code == 201


def test_iptal_sonrasi_dilim_yeniden_alinir(istemci, musteri_basligi, baska_musteri_basligi, masalar):
    rez_id = rezerve(istemci, musteri_basligi, masalar[0]).json()["id"]
    assert istemci.post(f"/rezervasyonlar/{rez_id}/iptal", headers=musteri_basligi).json()["durum"] == "iptal"
    assert rezerve(istemci, baska_musteri_basligi, masalar[0]).status_code == 201


def test_gecersiz_girdiler(istemci, musteri_basligi, masalar):
    dun = (date.today() - timedelta(days=1)).isoformat()
    assert rezerve(istemci, musteri_basligi, masalar[0], tarih=dun).status_code == 422
    assert rezerve(istemci, musteri_basligi, masalar[0], saat="19:30").status_code == 422
    assert rezerve(istemci, musteri_basligi, 999).status_code == 404
    assert rezerve(istemci, musteri_basligi, masalar[0], tarih=date.today().isoformat()).status_code == 201


def test_iptal_yetki_ve_tekrar(istemci, musteri_basligi, baska_musteri_basligi, personel_basligi, masalar):
    rez_id = rezerve(istemci, musteri_basligi, masalar[0]).json()["id"]
    assert istemci.post(f"/rezervasyonlar/{rez_id}/iptal", headers=baska_musteri_basligi).status_code == 403
    assert istemci.post("/rezervasyonlar/999/iptal", headers=musteri_basligi).status_code == 404
    assert istemci.post(f"/rezervasyonlar/{rez_id}/iptal", headers=personel_basligi).status_code == 200
    assert istemci.post(f"/rezervasyonlar/{rez_id}/iptal", headers=musteri_basligi).status_code == 409


def test_liste_musteri_kendi_personel_hepsi(istemci, musteri_basligi, baska_musteri_basligi, personel_basligi, masalar):
    rezerve(istemci, musteri_basligi, masalar[0])
    rezerve(istemci, baska_musteri_basligi, masalar[1])
    assert len(istemci.get("/rezervasyonlar", headers=musteri_basligi).json()) == 1
    assert len(istemci.get("/rezervasyonlar", headers=personel_basligi).json()) == 2


def test_unique_index_cift_aktif_satiri_engeller(db, musteri_basligi, masalar):
    tarih = date.today() + timedelta(days=1)
    db.add(Rezervasyon(kullanici_id=1, masa_id=masalar[0], tarih=tarih, saat_dilimi="19:00", kisi_sayisi=2))
    db.commit()
    # İptal edilmiş satır indekse takılmaz.
    db.add(Rezervasyon(kullanici_id=1, masa_id=masalar[0], tarih=tarih, saat_dilimi="19:00", kisi_sayisi=2, durum="iptal"))
    db.commit()

    db.add(Rezervasyon(kullanici_id=1, masa_id=masalar[0], tarih=tarih, saat_dilimi="19:00", kisi_sayisi=2))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_yaris_durumunda_index_409_dondurur(istemci, musteri_basligi, baska_musteri_basligi, masalar, monkeypatch):
    rezerve(istemci, musteri_basligi, masalar[0])
    # Ön sorgunun yarış yüzünden "boş" gördüğünü taklit et: geriye yalnız DB indeksi kalır.
    monkeypatch.setattr(rezervasyon_servisi, "aktif_rezervasyon_var", lambda *a: False)
    assert rezerve(istemci, baska_musteri_basligi, masalar[0]).status_code == 409
