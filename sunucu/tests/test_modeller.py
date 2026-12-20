from datetime import date

from sqlalchemy import inspect, select

from app.modeller import Kalem, Kullanici, Masa, Rezervasyon, Siparis, Urun


def test_tablolar_olusur(db):
    tablolar = set(inspect(db.get_bind()).get_table_names())
    assert {"kullanici", "kategori", "urun", "masa", "rezervasyon", "siparis", "kalem"} <= tablolar


def test_siparis_kalem_iliskisi(db, kategori):
    kullanici = Kullanici(ad="Ali", eposta="ali@ornek.com", sifre_hash="x")
    urun = Urun(ad="Pizza", fiyat_kurus=25000, kategori=kategori)
    db.add_all([kullanici, urun])
    db.flush()  # kullanici.id'nin dolması için INSERT'i commit'siz gönderir
    db.add(Siparis(kullanici_id=kullanici.id, kalemler=[Kalem(urun=urun, adet=2)]))
    db.commit()

    kayit = db.scalars(select(Siparis)).one()
    assert kayit.durum == "taslak"
    assert kayit.toplam_kurus is None
    assert kayit.kalemler[0].urun.ad == "Pizza"
    assert kayit.kalemler[0].birim_fiyat_kurus is None


def test_rezervasyon_varsayilan_aktif(db):
    kullanici = Kullanici(ad="Ayse", eposta="ayse@ornek.com", sifre_hash="x")
    masa = Masa(numara=1, kapasite=4)
    db.add_all([kullanici, masa])
    db.flush()
    db.add(Rezervasyon(kullanici_id=kullanici.id, masa_id=masa.id, tarih=date(2027, 1, 5), saat_dilimi="19:00", kisi_sayisi=2))
    db.commit()

    assert db.scalars(select(Rezervasyon)).one().durum == "aktif"
