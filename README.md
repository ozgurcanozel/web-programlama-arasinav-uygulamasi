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

Gereksinimler: Python 3.12 ve Node.js 24 LTS (en az 22), npm.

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

- **Ziyaretçi:** menüyü kategorilere göre görüntüleme (tükenmiş ürünler soluk gösterilir), müsait masa arama.
- **Müşteri:** sepete ekleme (sepet `localStorage`'da saklanır, sayfa yenilense de kaybolmaz), sipariş verme, siparişlerini sayfalı listede takip etme ve `alindi` durumundayken iptal etme, müsait masa arayıp rezervasyon yapma ve kendi rezervasyonunu iptal etme.
- **Personel:** mutfak panelinde aktif siparişleri en eskiden yeniye görme ve durumlarını ilerletme (liste 15 saniyede bir kendiliğinden yenilenir), ürün ekleme, fiyat değiştirme ve ürünü tükendi / mevcut yapma, masa ekleme, seçilen günün rezervasyonlarını görme.

### Sipariş Durumları

```
taslak -> alindi -> hazirlaniyor -> hazir -> teslim
          alindi -> iptal
```

Sipariş üç adımda verilir: boş taslak açılır (`POST /siparisler`), her sepet kalemi ayrı istekle eklenir (`POST /siparisler/{id}/kalemler`, yalnız taslağın sahibi), sonra sipariş onaylanır (`POST /siparisler/{id}/onayla`). Kalem gövdesinde fiyat yoktur. Birim fiyat ve toplam tutar onay anında sunucuda hesaplanır ve tek transaction'da yazılır; hata olursa geri alınır. Tükenmiş ürün içeren siparişin onayı ve geçersiz bir durum geçişi `409 Conflict` döner.

### Masa Rezervasyonu

Müşteri tarih, saat dilimi (12:00, 13:30, 19:00, 20:30) ve kişi sayısıyla müsait masaları arar ve birini ayırtır. Aynı masa, tarih ve saat dilimi için yalnızca bir aktif rezervasyon olabilir; çakışma `409`, geçmiş tarih ve masa kapasitesini aşan kişi sayısı `422` döner.

## Ekran Görüntüleri

**Menü ve sepet (müşteri):** kategori kısayolları ilgili bölüme götürür, sepet toplamı anında güncellenir.

![Menü sayfası ve dolu sepet](docs/ekran-goruntuleri/01-menu.png)

**Siparişlerim (müşteri):** sayfalı sipariş listesi; yalnız `alindi` durumundaki sipariş iptal edilebilir.

![Siparişlerim sayfası](docs/ekran-goruntuleri/02-siparislerim.png)

**Rezervasyonlar (müşteri):** 5 kişilik aramada yalnız kapasitesi yeten müsait masa listelenir.

![Müsait masa araması ve rezervasyon listesi](docs/ekran-goruntuleri/03-rezervasyon.png)

**Yetki denetimi:** müşteri, personele ait `/mutfak` adresini açtığında yetki mesajı görür.

![Yetkisiz sayfa mesajı](docs/ekran-goruntuleri/04-yetki-mesaji.png)

**Mutfak (personel):** aktif siparişler en eskiden yeniye sıralanır, durumları buradan ilerletilir.

![Mutfak paneli](docs/ekran-goruntuleri/05-mutfak.png)

**Yönetim (personel):** ürün ekleme, fiyat değiştirme ve ürünü tükendi / mevcut yapma.

![Yönetim sayfası](docs/ekran-goruntuleri/06-yonetim.png)

**Giriş:** e-posta ve şifreyle oturum açma; hesabı olmayan kayıt sayfasına geçer.

![Giriş sayfası](docs/ekran-goruntuleri/07-giris.png)

## API Uç Noktaları

| Yöntem | Yol | Açıklama |
|--------|-----|----------|
| GET | `/saglik` | Sunucu çalışıyor mu (`{"durum": "ok"}`) |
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

Proje kökünden:

```bash
(cd sunucu && pytest -q)
(cd istemci && npx tsc --noEmit -p tsconfig.app.json && npm run build)
```

Sunucuda 53 pytest testi vardır; bunların bir kısmı yetki durumlarını (`401`, `403`, sahiplik) denetler. Testler bellek içi SQLite kullanır, `restoran.db` dosyasına dokunmaz. `npm run build`, TypeScript tür denetimini (`tsc -b`) ve üretim derlemesini birlikte çalıştırır.

## Ek Puan Özellikleri

**E4 – Tek istekte sipariş.** Zorunlu üç adımlı akışın yanında, taslak sipariş kalemleriyle birlikte tek istekte de açılabilir; kalemler iç içe bir Pydantic listesiyle (`kalemler: list[KalemGirdi]`) alınır ve tek transaction'da yazılır. Denemek için `http://127.0.0.1:8000/docs` adresinde müşteri olarak yetkilendirip (`Authorize`) `POST /siparisler` isteğini şu gövdeyle gönderin, ardından dönen `id` ile `POST /siparisler/{id}/onayla` çağırın:

```json
{ "kalemler": [ { "urunId": 1, "adet": 2 }, { "urunId": 5, "adet": 1 } ] }
```

**E5 – Veritabanı düzeyi bileşik kısıt.** `rezervasyon` tablosunda `(masa_id, tarih, saat_dilimi)` için yalnız `durum = 'aktif'` satırları kapsayan kısmi UNIQUE indeks (`tek_aktif_rezervasyon`) vardır. Uygulama kodundaki denetimi aynı anda geçen iki istekten ikincisini veritabanı reddeder ve istemci `409` alır. Denemek için:

```bash
cd sunucu
pytest -q -k "unique_index or yaris_durumunda"
sqlite3 restoran.db ".schema rezervasyon"
```

## Bilinen Eksikler

- E1 (WebSocket ile canlı mutfak ekranı) yapılmadı; yerine sipariş listeleri 15 saniyede bir kendiliğinden yenilenir.
- E2 (docker compose), E3 (hız sınırlama, güvenlik başlıkları, sipariş boyut sınırı) ve E6 (günlük rapor) yapılmadı.
- Kategori eklemek için arayüz ve uç nokta yoktur; kategoriler başlangıç verisiyle (`python -m app.tohum`) gelir.
- Ürünün adı ve açıklaması arayüzden sonradan düzenlenemez; yönetim sayfası yalnız fiyatı ve tükendi / mevcut durumunu değiştirir.
- Mutfak paneli en çok 100 aktif sipariş gösterir.
- Siparişlerim sayfasında toplam sayfa sayısı gösterilmez; sipariş sayısı sayfa boyutunun tam katıysa son "Sonraki" boş bir sayfa açar.
- Sepet ayrı bir `/sepet` sayfasında değil, menünün yanında gösterilir.
- Model değişince var olan `restoran.db` güncellenmez (göç aracı yoktur); dosyayı silip `python -m app.tohum` çalıştırmak gerekir.
