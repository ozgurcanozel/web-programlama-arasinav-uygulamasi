import { useEffect, useState } from 'react'
import { istek } from '../api/istemci'
import type { Urun } from '../tipler'

function tlYaz(kurus: number): string {
  return (kurus / 100).toLocaleString('tr-TR', { style: 'currency', currency: 'TRY' })
}

export default function Menu() {
  const [urunler, setUrunler] = useState<Urun[]>([])
  const [hata, setHata] = useState<string | null>(null)
  const [yukleniyor, setYukleniyor] = useState(true)

  useEffect(() => {
    istek<Urun[]>('/urunler')
      .then(setUrunler)
      .catch((e: Error) => setHata(e.message))
      .finally(() => setYukleniyor(false))
  }, [])

  if (yukleniyor) return <p>Yükleniyor…</p>
  if (hata) return <p className="hata">{hata}</p>

  return (
    <section>
      <h1>Menü</h1>
      <ul className="urun-listesi">
        {urunler.map((urun) => (
          <li key={urun.id} className="kart">
            <span>{urun.ad}</span>
            <strong>{tlYaz(urun.fiyatKurus)}</strong>
          </li>
        ))}
      </ul>
    </section>
  )
}
