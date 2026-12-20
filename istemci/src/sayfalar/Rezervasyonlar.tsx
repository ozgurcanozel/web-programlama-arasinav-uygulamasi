import { useEffect, useState, type FormEvent } from 'react'
import { ApiHatasi, istek } from '../api/istemci'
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
  const musteri = kullanici?.rol === 'musteri'

  const [masalar, setMasalar] = useState<Masa[]>([])
  const [rezervasyonlar, setRezervasyonlar] = useState<Rezervasyon[]>([])
  const [yukleniyor, setYukleniyor] = useState(true)
  const [hata, setHata] = useState<string | null>(null)
  const [islemdeki, setIslemdeki] = useState<number | null>(null)
  // Personel listeyi güne göre süzer; müşteri kendi rezervasyonlarının hepsini görür.
  const [listeTarihi, setListeTarihi] = useState(bugunYerel)

  // Arama formu (kontrollü alanlar)
  const [tarih, setTarih] = useState(bugunYerel)
  const [saatDilimi, setSaatDilimi] = useState<SaatDilimi>('19:00')
  const [kisi, setKisi] = useState('2')
  // null = henüz aranmadı. Ölçüt değişince yine null: eski sonuçtan başka tarihin masası ayırtılmasın.
  const [musaitler, setMusaitler] = useState<Masa[] | null>(null)
  const [formHatasi, setFormHatasi] = useState<string | null>(null)
  const [gonderiliyor, setGonderiliyor] = useState(false)

  useEffect(() => {
    let gecersiz = false // tarih hızlı değişirse eski cevap yenisinin üstüne yazılmasın
    const yol = musteri ? '/rezervasyonlar' : `/rezervasyonlar?tarih=${listeTarihi}`
    Promise.all([istek<Masa[]>('/masalar'), istek<Rezervasyon[]>(yol)])
      .then(([masaListesi, rezervasyonListesi]) => {
        if (gecersiz) return
        setMasalar(masaListesi)
        setRezervasyonlar(rezervasyonListesi)
      })
      .catch((e: Error) => !gecersiz && setHata(e.message))
      .finally(() => setYukleniyor(false))
    return () => {
      gecersiz = true
    }
  }, [musteri, listeTarihi])

  const masaNumarasi = new Map(masalar.map((m) => [m.id, m.numara]))

  async function musaitleriGetir() {
    const sorgu = new URLSearchParams({ tarih, saatDilimi, kisi })
    setMusaitler(await istek<Masa[]>(`/masalar/musait?${sorgu}`))
  }

  async function ara(e: FormEvent) {
    e.preventDefault()
    setFormHatasi(null)
    setGonderiliyor(true)
    try {
      await musaitleriGetir()
    } catch (err) {
      setFormHatasi((err as Error).message) // geçmiş tarih 422
    } finally {
      setGonderiliyor(false)
    }
  }

  async function ayirt(masaId: number) {
    setFormHatasi(null)
    setGonderiliyor(true)
    try {
      const yeni = await istek<Rezervasyon>('/rezervasyonlar', {
        method: 'POST',
        body: JSON.stringify({ masaId, tarih, saatDilimi, kisiSayisi: Number(kisi) }),
      })
      setRezervasyonlar((liste) => [...liste, yeni].sort(sirala))
      setMusaitler(null)
    } catch (err) {
      setFormHatasi((err as Error).message)
      // 409: arama ile "Ayırt" arasında masa başkasına gitti; listeyi tazele.
      if (err instanceof ApiHatasi && err.durumKodu === 409) await musaitleriGetir().catch(() => setMusaitler(null))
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
        <>
          <form className="form-satiri" onSubmit={ara}>
            <label>
              Tarih
              <input
                type="date"
                value={tarih}
                min={bugunYerel()}
                onChange={(e) => { setTarih(e.target.value); setMusaitler(null) }}
                required
              />
            </label>
            <label>
              Saat
              <select
                value={saatDilimi}
                onChange={(e) => { setSaatDilimi(e.target.value as SaatDilimi); setMusaitler(null) }}
              >
                {SAAT_DILIMLERI.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
            <label>
              Kişi
              <input
                type="number"
                min={1}
                max={20}
                value={kisi}
                onChange={(e) => { setKisi(e.target.value); setMusaitler(null) }}
                required
              />
            </label>
            <button disabled={gonderiliyor}>{gonderiliyor ? 'Aranıyor…' : 'Müsait masaları ara'}</button>
            {formHatasi && <p className="hata tam-satir">{formHatasi}</p>}
          </form>

          {musaitler &&
            (musaitler.length === 0 ? (
              <p>Bu tarih ve saatte {kisi} kişilik boş masa yok.</p>
            ) : (
              <table className="tablo">
                <thead>
                  <tr>
                    <th>Masa</th>
                    <th>Kapasite</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {musaitler.map((m) => (
                    <tr key={m.id}>
                      <td>Masa {m.numara}</td>
                      <td>{m.kapasite} kişilik</td>
                      <td>
                        <button disabled={gonderiliyor} onClick={() => ayirt(m.id)}>
                          Ayırt
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ))}

          <h2>Rezervasyonlarım</h2>
        </>
      )}

      {!musteri && (
        <label>
          Gün{' '}
          <input type="date" value={listeTarihi} onChange={(e) => setListeTarihi(e.target.value)} required />
        </label>
      )}

      {hata && <p className="hata">{hata}</p>}
      {rezervasyonlar.length === 0 ? (
        <p>{musteri ? 'Henüz rezervasyonun yok.' : 'Bu gün için rezervasyon yok.'}</p>
      ) : (
        <table className="tablo">
          <thead>
            <tr>
              <th>Tarih</th>
              <th>Saat</th>
              <th>Masa</th>
              <th>Kişi</th>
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
                <td>{r.kisiSayisi}</td>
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
