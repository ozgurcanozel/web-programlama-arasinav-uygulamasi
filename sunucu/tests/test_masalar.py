def test_masa_ekle_ve_listele(istemci, musteri_basligi, personel_basligi):
    assert istemci.post("/masalar", json={"numara": 1, "kapasite": 4}).status_code == 401
    assert istemci.post("/masalar", json={"numara": 1, "kapasite": 4}, headers=musteri_basligi).status_code == 403

    istemci.post("/masalar", json={"numara": 2, "kapasite": 2}, headers=personel_basligi)
    istemci.post("/masalar", json={"numara": 1, "kapasite": 4}, headers=personel_basligi)

    assert [m["numara"] for m in istemci.get("/masalar").json()] == [1, 2]


def test_ayni_numara_409(istemci, personel_basligi):
    istemci.post("/masalar", json={"numara": 1, "kapasite": 4}, headers=personel_basligi)
    yanit = istemci.post("/masalar", json={"numara": 1, "kapasite": 6}, headers=personel_basligi)
    assert yanit.status_code == 409


def test_gecersiz_kapasite_422(istemci, personel_basligi):
    assert istemci.post("/masalar", json={"numara": 3, "kapasite": 0}, headers=personel_basligi).status_code == 422
    assert istemci.post("/masalar", json={"numara": 3, "kapasite": 21}, headers=personel_basligi).status_code == 422
