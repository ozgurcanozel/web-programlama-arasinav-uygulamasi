import { useEffect, useState, type FormEvent } from 'react'
import { istek } from '../api/istemci'
import Fiyat from '../bilesenler/Fiyat'
import type { Kategori, Masa, Urun } from '../tipler'

// Personel TL yazar ("19,99"), sunucuya kuruş (1999) gider.
// Math.round şart: 19.99 * 100 = 1998.9999999999998 olur, sunucunun int alanı bunu reddeder.
function tlKurusa(deger: string): number | null {
  const tl = Number(deger.replace(',', '.'))
  return Number.isFinite(tl) && tl > 0 ? Math.round(tl * 100) : null
}

// Tek satırın kendi fiyat kutusu state'i olsun diye ayrı bileşen.
function UrunSatiri({ urun, kategoriAdi, onGuncel }: { urun: Urun; kategoriAdi: string; onGuncel: (u: Urun) => void }) {
  const [fiyatTl, setFiyatTl] = useState((urun.fiyatKurus / 100).toFixed(2))
  const [hata, setHata] = useState<string | null>(null)
  const [mesgul, setMesgul] = useState(false)

  async function guncelle(degisiklik: Partial<Pick<Urun, 'fiyatKurus' | 'aktif'>>) {
    setHata(null)
    setMesgul(true)
    try {
      onGuncel(await istek<Urun>(`/urunler/${urun.id}`, { method: 'PATCH', body: JSON.stringify(degisiklik) }))
    } catch (e) {
      setHata((e as Error).message)
    } finally {
      setMesgul(false)
    }
  }

  function fiyatKaydet() {
    const kurus = tlKurusa(fiyatTl)
    if (kurus === null) setHata('Geçerli bir fiyat girin')
    else guncelle({ fiyatKurus: kurus })
  }

  return (
    <tr className={urun.aktif ? undefined : 'soluk'}>
      <td>{urun.ad}</td>
      <td>{kategoriAdi}</td>
      <td>
        <div className="satir-ici">
          <input className="dar" inputMode="decimal" value={fiyatTl} onChange={(e) => setFiyatTl(e.target.value)} aria-label={`${urun.ad} fiyatı (TL)`} />
          <button className="ikincil" disabled={mesgul} onClick={fiyatKaydet}>
            Kaydet
          </button>
        </div>
        {hata && <small className="hata">{hata}</small>}
      </td>
      <td>
        <Fiyat kurus={urun.fiyatKurus} />
      </td>
      <td>
        <button className="ikincil" disabled={mesgul} onClick={() => guncelle({ aktif: !urun.aktif })}>
          {urun.aktif ? 'Tükendi yap' : 'Mevcut yap'}
        </button>
      </td>
    </tr>
  )
}

export default function Yonetim() {
  const [urunler, setUrunler] = useState<Urun[]>([])
  const [kategoriler, setKategoriler] = useState<Kategori[]>([])
  const [masalar, setMasalar] = useState<Masa[]>([])
  const [yukleniyor, setYukleniyor] = useState(true)
  const [hata, setHata] = useState<string | null>(null)

  const [yeniAd, setYeniAd] = useState('')
  const [yeniKategori, setYeniKategori] = useState('')
  const [yeniAciklama, setYeniAciklama] = useState('')
  const [yeniFiyat, setYeniFiyat] = useState('')
  const [urunHatasi, setUrunHatasi] = useState<string | null>(null)

  const [yeniNumara, setYeniNumara] = useState('')
  const [yeniKapasite, setYeniKapasite] = useState('4')
  const [masaHatasi, setMasaHatasi] = useState<string | null>(null)

  useEffect(() => {
    // /urunler tükenmişler dahil hepsini verir; kategori listesi /menu'den alınır.
    Promise.all([istek<Urun[]>('/urunler'), istek<Kategori[]>('/menu'), istek<Masa[]>('/masalar')])
      .then(([u, k, m]) => {
        setUrunler(u)
        setKategoriler(k)
        if (k.length > 0) setYeniKategori(String(k[0].id))
        setMasalar(m)
      })
      .catch((e: Error) => setHata(e.message))
      .finally(() => setYukleniyor(false))
  }, [])

  async function urunEkle(e: FormEvent) {
    e.preventDefault()
    setUrunHatasi(null)
    const fiyatKurus = tlKurusa(yeniFiyat)
    if (fiyatKurus === null) return setUrunHatasi('Geçerli bir fiyat girin')
    try {
      const urun = await istek<Urun>('/urunler', { method: 'POST', body: JSON.stringify({ kategoriId: Number(yeniKategori), ad: yeniAd, aciklama: yeniAciklama, fiyatKurus }) })
      setUrunler((liste) => [...liste, urun].sort((a, b) => a.ad.localeCompare(b.ad, 'tr')))
      setYeniAd('')
      setYeniAciklama('')
      setYeniFiyat('')
    } catch (err) {
      setUrunHatasi((err as Error).message)
    }
  }

  async function masaEkle(e: FormEvent) {
    e.preventDefault()
    setMasaHatasi(null)
    try {
      const masa = await istek<Masa>('/masalar', {
        method: 'POST',
        body: JSON.stringify({ numara: Number(yeniNumara), kapasite: Number(yeniKapasite) }),
      })
      setMasalar((liste) => [...liste, masa].sort((a, b) => a.numara - b.numara))
      setYeniNumara('')
    } catch (err) {
      // Aynı numara: sunucudan 409 "Bu numarada masa zaten var"
      setMasaHatasi((err as Error).message)
    }
  }

  const kategoriAdi = new Map(kategoriler.map((k) => [k.id, k.ad]))

  // Satır güncellenince listedeki eski hâlini sunucunun döndürdüğüyle değiştir.
  const urunGuncel = (guncel: Urun) => setUrunler((liste) => liste.map((u) => (u.id === guncel.id ? guncel : u)))

  if (yukleniyor) return <p>Yükleniyor…</p>
  if (hata) return <p className="hata">{hata}</p>

  return (
    <>
      <section>
        <h1>Ürünler</h1>
        <form className="form-satiri" onSubmit={urunEkle}>
          <label>
            Kategori
            <select value={yeniKategori} onChange={(e) => setYeniKategori(e.target.value)} required>
              {kategoriler.map((k) => (
                <option key={k.id} value={k.id}>
                  {k.ad}
                </option>
              ))}
            </select>
          </label>
          <label>
            Ad
            <input value={yeniAd} onChange={(e) => setYeniAd(e.target.value)} required maxLength={100} />
          </label>
          <label>
            Açıklama
            <input value={yeniAciklama} onChange={(e) => setYeniAciklama(e.target.value)} maxLength={300} />
          </label>
          <label>
            Fiyat (TL)
            <input className="dar" inputMode="decimal" value={yeniFiyat} onChange={(e) => setYeniFiyat(e.target.value)} required />
          </label>
          <button>Ürün ekle</button>
          {urunHatasi && <p className="hata tam-satir">{urunHatasi}</p>}
        </form>
        <table className="tablo">
          <thead>
            <tr>
              <th>Ad</th>
              <th>Kategori</th>
              <th>Yeni fiyat (TL)</th>
              <th>Geçerli fiyat</th>
              <th>Durum</th>
            </tr>
          </thead>
          <tbody>
            {urunler.map((u) => (
              <UrunSatiri key={u.id} urun={u} kategoriAdi={kategoriAdi.get(u.kategoriId) ?? '-'} onGuncel={urunGuncel} />
            ))}
          </tbody>
        </table>
      </section>

      <section>
        <h1>Masalar</h1>
        <form className="form-satiri" onSubmit={masaEkle}>
          <label>
            Numara
            <input className="dar" type="number" min={1} value={yeniNumara} onChange={(e) => setYeniNumara(e.target.value)} required />
          </label>
          <label>
            Kapasite
            <input className="dar" type="number" min={1} max={20} value={yeniKapasite} onChange={(e) => setYeniKapasite(e.target.value)} required />
          </label>
          <button>Masa ekle</button>
          {masaHatasi && <p className="hata tam-satir">{masaHatasi}</p>}
        </form>
        <table className="tablo">
          <thead>
            <tr>
              <th>Numara</th>
              <th>Kapasite</th>
            </tr>
          </thead>
          <tbody>
            {masalar.map((m) => (
              <tr key={m.id}>
                <td>Masa {m.numara}</td>
                <td>{m.kapasite} kişilik</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  )
}
