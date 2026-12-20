# Restoran Sipariş ve Masa Rezervasyonu

IST4017 Web Programlama dönem projesi. Müşteriler menüden sipariş verir ve masa rezervasyonu yapar; personel siparişleri mutfak panelinden yönetir, ürün ve masa ekler.

## Teknoloji Yığını

| Katman | Teknolojiler |
|--------|--------------|
| Ön yüz | React 19, TypeScript, Vite, react-router, düz CSS |
| Arka uç | Python 3.12, FastAPI, Pydantic 2, SQLAlchemy 2, SQLite |
| Kimlik doğrulama | bcrypt, PyJWT, OAuth2 password akışı |
| Test | pytest, FastAPI TestClient |

## Klasör Yapısı

```
sunucu/
  app/          FastAPI uygulaması (modeller, şemalar, servisler, rotalar)
  tests/        pytest testleri
istemci/
  src/          React uygulaması (api, context, hooks, bilesenler, sayfalar)
```

## Kurulum

Gereksinimler: Python 3.12 ve Node.js 20 veya üzeri.

### Sunucu

```bash
cd sunucu
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

`.env` dosyasındaki `SECRET_KEY` değerini uzun ve rastgele bir değerle değiştirin. Örnek üretim komutu:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Başlangıç verisini (demo kullanıcılar, ürünler, masalar) yükleyip sunucuyu başlatın:

```bash
python -m app.tohum
uvicorn app.main:app --reload
```

Sunucu `http://127.0.0.1:8000` adresinde çalışır. API belgesi: `http://127.0.0.1:8000/docs`.

### İstemci

Ayrı bir terminalde:

```bash
cd istemci
npm install
npm run dev
```

Uygulama `http://localhost:5173` adresinde açılır. Vite, `/api` ile başlayan istekleri sunucuya yönlendirir; bu nedenle CORS ayarı gerekmez.

## Demo Hesapları

| Rol | E-posta | Şifre |
|-----|---------|-------|
| Personel | personel@restoran.com | personel123 |
| Müşteri | musteri@restoran.com | musteri123 |

Yeni müşteri hesabı kayıt sayfasından da oluşturulabilir.

## Özellikler

- **Müşteri:** menüyü görüntüleme, sepete ekleme, sipariş verme, siparişlerini takip etme, masa rezervasyonu yapma ve iptal etme.
- **Personel:** mutfak panelinde sipariş durumlarını ilerletme, ürün ekleme ve düzenleme, masa ekleme.

### Sipariş Durumları

```
taslak -> alindi -> hazirlaniyor -> hazir -> teslim
          alindi -> iptal
```

Geçersiz bir durum geçişi `409 Conflict` döner. Birim fiyat ve toplam tutar sipariş onayında sunucuda hesaplanır; istemci fiyat göndermez.

### Masa Rezervasyonu

Müşteri tarih, saat dilimi (12:00, 13:30, 19:00, 20:30) ve kişi sayısıyla müsait masaları arar ve birini ayırtır. Aynı masa, tarih ve saat dilimi için yalnızca bir aktif rezervasyon olabilir; çakışma `409`, geçmiş tarih ve masa kapasitesini aşan kişi sayısı `422` döner.

## API Uç Noktaları

| Yöntem | Yol | Açıklama |
|--------|-----|----------|
| POST | `/auth/kayit` | Müşteri kaydı |
| POST | `/auth/token` | Giriş (form-encoded), JWT döner |
| GET | `/auth/ben` | Oturumdaki kullanıcı |
| GET | `/menu` | Kategoriler ve içlerindeki ürünler (tükenmişler dahil) |
| GET | `/urunler` | Tüm ürünler (tükenmişler `aktif: false` ile) |
| POST | `/urunler` | Ürün ekleme (personel; kategori zorunlu) |
| PATCH | `/urunler/{id}` | Fiyat değiştirme, tükendi / mevcut yapma (personel) |
| GET | `/masalar` | Masalar |
| GET | `/masalar/musait?tarih=&saatDilimi=&kisi=` | Müsait masa araması (herkese açık; geçmiş tarih `422`) |
| POST | `/masalar` | Masa ekleme (personel) |
| POST | `/siparisler` | Taslak sipariş oluşturma (gövde `{}` ile boş; `kalemler` ile tek istekte) |
| POST | `/siparisler/{id}/kalemler` | Taslağa kalem ekleme (yalnız sahibi; fiyat gönderilmez) |
| GET | `/siparisler?sayfa=&boyut=&aktif=` | Siparişleri listeleme (sayfalı, varsayılan 20; müşteri kendininkileri; `aktif=true` mutfak için en eskiden yeniye) |
| GET | `/siparisler/{id}` | Sipariş detayı |
| POST | `/siparisler/{id}/onayla` | Siparişi onaylama |
| PATCH | `/siparisler/{id}/durum` | Durum güncelleme (personel); müşteri yalnız kendi siparişini iptal edebilir |
| POST | `/rezervasyonlar` | Rezervasyon oluşturma |
| GET | `/rezervasyonlar?tarih=` | Rezervasyonları listeleme (müşteri kendininkileri; personel tarihe göre süzebilir) |
| POST | `/rezervasyonlar/{id}/iptal` | Rezervasyon iptali |

Hata denetim sırası: `401` (kimlik) → `403` (rol veya sahiplik) → `404` → `409`/`422` (iş kuralı).

## Test ve Kontrol

```bash
cd sunucu && pytest -q
cd istemci && npm run build
```

`npm run build`, TypeScript tür denetimini (`tsc -b`) ve üretim derlemesini birlikte çalıştırır.
