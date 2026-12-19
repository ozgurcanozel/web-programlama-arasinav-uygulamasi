import { useEffect, useState, type FormEvent } from 'react'
import { istek } from '../api/istemci'
import { useKimlik } from '../hooks/useKimlik'
import { SAAT_DILIMLERI, type Masa, type Rezervasyon, type SaatDilimi } from '../tipler'

// toISOString() UTC verir; Türkiye'de 00:00–03:00 arası dünü gösterirdi. Yerel tarihi elle kur.
function bugunYerel(): string {
  const d = new Date()
  const iki = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${iki(d.getMonth() + 1)}-${iki(d.getDate())}`
}

// "2027-01-05" → "05.01.2027". Date nesnesine çevirmiyoruz: saat dilimi kaymasına yol açmasın.
const tarihYaz = (tarih: string) => tarih.split('-').reverse().join('.')

// "YYYY-MM-DD HH:MM" metinleri alfabetik sıralanınca zamana göre de sıralanmış olur.
const sirala = (a: Rezervasyon, b: Rezervasyon) =>
  `${a.tarih} ${a.saatDilimi}`.localeCompare(`${b.tarih} ${b.saatDilimi}`)

export default function Rezervasyonlar() {
  const { kullanici } = useKimlik()
  const [masalar, setMasalar] = useState<Masa[]>([])
  const [rezervasyonlar, setRezervasyonlar] = useState<Rezervasyon[]>([])
  const [yukleniyor, setYukleniyor] = useState(true)
  const [hata, setHata] = useState<string | null>(null)
  const [islemdeki, setIslemdeki] = useState<number | null>(null)

  const [masaId, setMasaId] = useState('')
  const [tarih, setTarih] = useState(bugunYerel)
  const [saatDilimi, setSaatDilimi] = useState<SaatDilimi>('19:00')
  const [formHatasi, setFormHatasi] = useState<string | null>(null)
  const [gonderiliyor, setGonderiliyor] = useState(false)

  const musteri = kullanici?.rol === 'musteri'

  useEffect(() => {
    // İki istek paralel gider; ikisi de gelince ekran tek seferde dolar.
    Promise.all([istek<Masa[]>('/masalar'), istek<Rezervasyon[]>('/rezervasyonlar')])
      .then(([masaListesi, rezervasyonListesi]) => {
        setMasalar(masaListesi)
        setRezervasyonlar(rezervasyonListesi)
        if (masaListesi.length > 0) setMasaId(String(masaListesi[0].id))
      })
      .catch((e: Error) => setHata(e.message))
      .finally(() => setYukleniyor(false))
  }, [])

  const masaNumarasi = new Map(masalar.map((m) => [m.id, m.numara]))

  async function rezerveEt(e: FormEvent) {
    e.preventDefault()
    setFormHatasi(null)
    setGonderiliyor(true)
    try {
      const yeni = await istek<Rezervasyon>('/rezervasyonlar', {
        method: 'POST',
        body: JSON.stringify({ masaId: Number(masaId), tarih, saatDilimi }),
      })
      setRezervasyonlar((liste) => [...liste, yeni].sort(sirala))
    } catch (err) {
      // Çakışma (409) ve geçmiş tarih (422) burada sunucunun mesajıyla görünür.
      setFormHatasi((err as Error).message)
    } finally {
      setGonderiliyor(false)
    }
  }

  async function iptalEt(id: number) {
    setIslemdeki(id)
    setHata(null)
    try {
      const guncel = await istek<Rezervasyon>(`/rezervasyonlar/${id}/iptal`, { method: 'POST' })
      setRezervasyonlar((liste) => liste.map((r) => (r.id === guncel.id ? guncel : r)))
    } catch (err) {
      setHata((err as Error).message)
    } finally {
      setIslemdeki(null)
    }
  }

  if (yukleniyor) return <p>Yükleniyor…</p>

  return (
    <section>
      <h1>Rezervasyonlar</h1>

      {musteri && (
        <form className="form-satiri" onSubmit={rezerveEt}>
          <label>
            Masa
            <select value={masaId} onChange={(e) => setMasaId(e.target.value)} required>
              {masalar.map((m) => (
                <option key={m.id} value={m.id}>
                  Masa {m.numara} ({m.kapasite} kişilik)
                </option>
              ))}
            </select>
          </label>
          <label>
            Tarih
            <input type="date" value={tarih} min={bugunYerel()} onChange={(e) => setTarih(e.target.value)} required />
          </label>
          <label>
            Saat
            <select value={saatDilimi} onChange={(e) => setSaatDilimi(e.target.value as SaatDilimi)}>
              {SAAT_DILIMLERI.map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
          </label>
          <button disabled={gonderiliyor || masalar.length === 0}>
            {gonderiliyor ? 'Gönderiliyor…' : 'Rezerve et'}
          </button>
          {formHatasi && <p className="hata tam-satir">{formHatasi}</p>}
        </form>
      )}

      {hata && <p className="hata">{hata}</p>}
      {rezervasyonlar.length === 0 ? (
        <p>Henüz rezervasyon yok.</p>
      ) : (
        <table className="tablo">
          <thead>
            <tr>
              <th>Tarih</th>
              <th>Saat</th>
              <th>Masa</th>
              {!musteri && <th>Müşteri</th>}
              <th>Durum</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {rezervasyonlar.map((r) => (
              <tr key={r.id} className={r.durum === 'iptal' ? 'soluk' : undefined}>
                <td>{tarihYaz(r.tarih)}</td>
                <td>{r.saatDilimi}</td>
                <td>{masaNumarasi.get(r.masaId) ?? r.masaId}</td>
                {!musteri && <td>#{r.kullaniciId}</td>}
                <td>{r.durum === 'aktif' ? 'Aktif' : 'İptal'}</td>
                <td>
                  {r.durum === 'aktif' && (
                    <button className="ikincil" disabled={islemdeki === r.id} onClick={() => iptalEt(r.id)}>
                      İptal
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}
