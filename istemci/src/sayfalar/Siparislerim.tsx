import SiparisKarti from '../bilesenler/SiparisKarti'
import { useSiparisler } from '../hooks/useSiparisler'
import { useUrunler } from '../hooks/useUrunler'

export default function Siparislerim() {
  const { urunler } = useUrunler()
  const { siparisler, yukleniyor, hata, islemdeki, islem, durumDegistir } = useSiparisler()
  const urunAdi = new Map(urunler.map((u) => [u.id, u.ad]))

  if (yukleniyor) return <p>Yükleniyor…</p>

  return (
    <section>
      <h1>Siparişlerim</h1>
      {hata && <p className="hata">{hata}</p>}
      {siparisler.length === 0 && <p>Henüz siparişin yok.</p>}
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
    </section>
  )
}
