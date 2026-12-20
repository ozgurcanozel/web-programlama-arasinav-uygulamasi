# İstemci (React + TypeScript + Vite)

Restoran sipariş ve masa rezervasyonu uygulamasının ön yüzü. Kurulum, sunucu ve API ayrıntıları için kök dizindeki `README.md` dosyasına bakın.

## Çalıştırma

```bash
npm install
npm run dev
```

Geliştirme sunucusu `/api` ile başlayan istekleri `http://127.0.0.1:8000` adresindeki FastAPI sunucusuna yönlendirir (`vite.config.ts`). Bu nedenle sunucunun ayrıca çalışıyor olması gerekir.

## Kontrol

```bash
npm run build
```

`npm run build`, TypeScript tür denetimini (`tsc -b`) ve üretim derlemesini birlikte çalıştırır.

## Klasör yapısı

- `src/api/` — sunucuya istek atan `fetch` sarmalayıcısı ve token saklama
- `src/context/` — oturum (kimlik) bilgisini tüm uygulamaya dağıtan context
- `src/hooks/` — `useKimlik`, `useUrunler`, `useSiparisler`
- `src/bilesenler/` — tekrar kullanılan bileşenler (`DurumRozeti`, `Fiyat`, `KorumaliRota`, `SiparisKarti`)
- `src/sayfalar/` — rota başına bir sayfa (Menü, Siparişlerim, Mutfak, Rezervasyonlar, Yönetim, Giriş, Kayıt)
- `src/tipler.ts` — sunucudan gelen verilerin TypeScript türleri
