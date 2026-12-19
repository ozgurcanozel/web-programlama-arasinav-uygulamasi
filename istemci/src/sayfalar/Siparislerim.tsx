import { useEffect, useState } from 'react'
import { istek } from '../api/istemci'
import DurumRozeti from '../bilesenler/DurumRozeti'
import Fiyat from '../bilesenler/Fiyat'
import { useUrunler } from '../hooks/useUrunler'
import type { Siparis } from '../tipler'

export default function Siparislerim() {
  const { urunler } = useUrunler()
  const [siparisler, setSiparisler] = useState<Siparis[]>([])
  const [yukleniyor, setYukleniyor] = useState(true)
  const [hata, setHata] = useState<string | null>(null)
  const [islemdeki, setIslemdeki] = useState<number | null>(null) // düğmesi kilitli sipariş

  useEffect(() => {
    istek<Siparis[]>('/siparisler')
      .then(setSiparisler)
      .catch((e: Error) => setHata(e.message))
      .finally(() => setYukleniyor(false))
  }, [])

  // Pasif ürünler /urunler'de yoktur; adı bulunamazsa id gösterilir.
  const urunAdi = new Map(urunler.map((u) => [u.id, u.ad]))

  async function islem(siparisId: number, yol: string, secenekler: RequestInit) {
    setIslemdeki(siparisId)
    setHata(null)
    try {
      const guncel = await istek<Siparis>(`/siparisler/${siparisId}${yol}`, secenekler)
      // Listeyi baştan çekmek yerine yalnız değişen siparişi sunucunun döndürdüğüyle değiştir.
      setSiparisler((liste) => liste.map((s) => (s.id === guncel.id ? guncel : s)))
    } catch (e) {
      setHata((e as Error).message)
    } finally {
      setIslemdeki(null)
    }
  }

  if (yukleniyor) return <p>Yükleniyor…</p>

  return (
    <section>
      <h1>Siparişlerim</h1>
      {hata && <p className="hata">{hata}</p>}
      {siparisler.length === 0 && <p>Henüz siparişin yok.</p>}
      <ul className="siparis-listesi">
        {siparisler.map((s) => (
          <li key={s.id} className="siparis-karti">
            <header>
              <strong>Sipariş #{s.id}</strong>
              <DurumRozeti durum={s.durum} />
            </header>
            <small>{new Date(s.olusturmaZamani).toLocaleString('tr-TR')}</small>
            <ul>
              {s.kalemler.map((k) => (
                <li key={k.id}>
                  {k.adet} × {urunAdi.get(k.urunId) ?? `Ürün #${k.urunId}`}
                  {k.birimFiyatKurus !== null && (
                    <> — <Fiyat kurus={k.birimFiyatKurus} /></>
                  )}
                </li>
              ))}
            </ul>
            <footer>
              <span>
                Toplam: {s.toplamKurus === null ? 'onay bekliyor' : <strong><Fiyat kurus={s.toplamKurus} /></strong>}
              </span>
              {s.durum === 'taslak' && (
                <button disabled={islemdeki === s.id} onClick={() => islem(s.id, '/onayla', { method: 'POST' })}>
                  Onayla
                </button>
              )}
              {s.durum === 'alindi' && (
                <button
                  disabled={islemdeki === s.id}
                  onClick={() => islem(s.id, '/durum', { method: 'PATCH', body: JSON.stringify({ durum: 'iptal' }) })}
                >
                  İptal et
                </button>
              )}
            </footer>
          </li>
        ))}
      </ul>
    </section>
  )
}
