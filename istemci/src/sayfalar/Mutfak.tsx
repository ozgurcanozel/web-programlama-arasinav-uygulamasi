import { useState } from 'react'
import SiparisKarti from '../bilesenler/SiparisKarti'
import { useSiparisler } from '../hooks/useSiparisler'
import { useUrunler } from '../hooks/useUrunler'
import type { SiparisDurumu } from '../tipler'

// Yalnız düğme göstermek için; geçişin geçerli olup olmadığına sunucu karar verir (409).
const SONRAKI: Partial<Record<SiparisDurumu, { durum: SiparisDurumu; etiket: string }>> = {
  alindi: { durum: 'hazirlaniyor', etiket: 'Hazırlanmaya başla' },
  hazirlaniyor: { durum: 'hazir', etiket: 'Hazır' },
  hazir: { durum: 'teslim', etiket: 'Teslim edildi' },
}

export default function Mutfak() {
  const { urunler } = useUrunler()
  const [bitenleriGoster, setBitenleriGoster] = useState(false)
  // Aktifler sunucuda süzülür ve en eskiden yeniye gelir; sayfalama eski bir siparişi gizlemesin diye boyut geniş.
  // shortcut: 100'den fazla aktif sipariş olursa fazlası görünmez; o ölçekte mutfağa da sayfa düğmesi gerekir.
  const yol = bitenleriGoster ? '/siparisler?boyut=100' : '/siparisler?aktif=true&boyut=100'
  const { siparisler, yukleniyor, hata, islemdeki, yenile, durumDegistir } = useSiparisler(yol)
  const urunAdi = new Map(urunler.map((u) => [u.id, u.ad]))

  if (yukleniyor) return <p>Yükleniyor…</p>

  return (
    <section>
      <div className="baslik-satiri">
        <h1>Mutfak</h1>
        <label>
          <input type="checkbox" checked={bitenleriGoster} onChange={(e) => setBitenleriGoster(e.target.checked)} />{' '}
          Bitenleri de göster
        </label>
        <button onClick={yenile}>Yenile</button>
        <small>15 sn’de bir kendiliğinden yenilenir</small>
      </div>
      {hata && <p className="hata">{hata}</p>}
      {siparisler.length === 0 && <p>Bekleyen sipariş yok.</p>}
      <ul className="siparis-listesi">
        {siparisler.map((s) => {
          const sonraki = SONRAKI[s.durum]
          return (
            <SiparisKarti key={s.id} siparis={s} urunAdi={urunAdi}>
              <small>Müşteri #{s.kullaniciId}</small>
              {sonraki && (
                <button disabled={islemdeki === s.id} onClick={() => durumDegistir(s.id, sonraki.durum)}>
                  {sonraki.etiket}
                </button>
              )}
              {s.durum === 'alindi' && (
                <button className="ikincil" disabled={islemdeki === s.id} onClick={() => durumDegistir(s.id, 'iptal')}>
                  İptal
                </button>
              )}
            </SiparisKarti>
          )
        })}
      </ul>
    </section>
  )
}
