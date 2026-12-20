import { useState } from 'react'
import SiparisKarti from '../bilesenler/SiparisKarti'
import { useSiparisler } from '../hooks/useSiparisler'
import { useUrunler } from '../hooks/useUrunler'

const BOYUT = 10

export default function Siparislerim() {
  const { urunler } = useUrunler()
  const [sayfa, setSayfa] = useState(1)
  const { siparisler, yukleniyor, hata, islemdeki, islem, durumDegistir } = useSiparisler(
    `/siparisler?sayfa=${sayfa}&boyut=${BOYUT}`,
  )
  const urunAdi = new Map(urunler.map((u) => [u.id, u.ad]))

  if (yukleniyor) return <p>Yükleniyor…</p>

  return (
    <section>
      <h1>Siparişlerim</h1>
      {hata && <p className="hata">{hata}</p>}
      {siparisler.length === 0 && <p>{sayfa === 1 ? 'Henüz siparişin yok.' : 'Bu sayfada sipariş yok.'}</p>}
      <ul className="siparis-listesi">
        {siparisler.map((s) => (
          <SiparisKarti key={s.id} siparis={s} urunAdi={urunAdi}>
            {s.durum === 'taslak' && (
              <button disabled={islemdeki === s.id} onClick={() => islem(s.id, '/onayla', { method: 'POST' })}>
                Onayla
              </button>
            )}
            {s.durum === 'alindi' && (
              <button disabled={islemdeki === s.id} onClick={() => durumDegistir(s.id, 'iptal')}>
                İptal et
              </button>
            )}
          </SiparisKarti>
        ))}
      </ul>
      <nav className="sayfalama" aria-label="Sayfalar">
        <button className="ikincil" disabled={sayfa === 1} onClick={() => setSayfa((s) => s - 1)}>
          Önceki
        </button>
        <span>Sayfa {sayfa}</span>
        {/* shortcut: toplam sayı bilinmiyor; sayfa tam doluysa sonraki olabilir (boş çıkabilir). */}
        <button className="ikincil" disabled={siparisler.length < BOYUT} onClick={() => setSayfa((s) => s + 1)}>
          Sonraki
        </button>
      </nav>
    </section>
  )
}
