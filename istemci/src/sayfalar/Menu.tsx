import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { istek } from '../api/istemci'
import Fiyat from '../bilesenler/Fiyat'
import { useKimlik } from '../hooks/useKimlik'
import { useUrunler } from '../hooks/useUrunler'
import type { Siparis } from '../tipler'

export default function Menu() {
  const { urunler, hata, yukleniyor } = useUrunler()
  const { kullanici } = useKimlik()
  const navigate = useNavigate()
  const [sepet, setSepet] = useState<Record<number, number>>({}) // { urunId: adet }
  const [gonderiliyor, setGonderiliyor] = useState(false)
  const [siparisHatasi, setSiparisHatasi] = useState<string | null>(null)

  const musteri = kullanici?.rol === 'musteri'
  const sepetKalemleri = urunler.filter((u) => sepet[u.id]).map((u) => ({ urun: u, adet: sepet[u.id] }))
  // Yalnız bilgi amaçlı; sunucuya gönderilmez. Geçerli toplamı onayda sunucu hesaplar.
  const tahminiToplam = sepetKalemleri.reduce((t, k) => t + k.urun.fiyatKurus * k.adet, 0)

  function adetDegistir(urunId: number, fark: number) {
    // Önceki state'ten türet: hızlı art arda tıklamalarda değer kaybolmaz.
    setSepet((onceki) => {
      const yeni = { ...onceki }
      const adet = Math.min((onceki[urunId] ?? 0) + fark, 50) // sunucudaki üst sınırla aynı
      if (adet <= 0) delete yeni[urunId]
      else yeni[urunId] = adet
      return yeni
    })
  }

  async function siparisVer() {
    setGonderiliyor(true)
    setSiparisHatasi(null)
    let taslak: Siparis | null = null
    try {
      // 1) Boş taslak, 2) kalemler (fiyat YOK: yalnız ürün ve adet), 3) onay.
      taslak = await istek<Siparis>('/siparisler', { method: 'POST', body: '{}' })
      const siparisId = taslak.id
      await Promise.all(
        sepetKalemleri.map((k) =>
          istek(`/siparisler/${siparisId}/kalemler`, {
            method: 'POST',
            body: JSON.stringify({ urunId: k.urun.id, adet: k.adet }),
          }),
        ),
      )
      setSepet({}) // kalemler sunucuda, sepet artık orada
      await istek<Siparis>(`/siparisler/${taslak.id}/onayla`, { method: 'POST' })
      navigate('/siparislerim')
    } catch (e) {
      const mesaj = (e as Error).message
      setSiparisHatasi(taslak ? `${mesaj}. Sipariş taslak olarak kaydedildi, Siparişlerim'den onaylayabilirsin.` : mesaj)
    } finally {
      setGonderiliyor(false)
    }
  }

  if (yukleniyor) return <p>Yükleniyor…</p>
  if (hata) return <p className="hata">{hata}</p>

  return (
    <div className={musteri ? 'menu-duzen' : undefined}>
      <section>
        <h1>Menü</h1>
        {!kullanici && (
          <p>
            Sipariş vermek için <Link to="/giris">giriş yap</Link>.
          </p>
        )}
        <ul className="urun-listesi">
          {urunler.map((urun) => (
            <li key={urun.id} className="kart">
              <span>{urun.ad}</span>
              <strong>
                <Fiyat kurus={urun.fiyatKurus} />
              </strong>
              {musteri && (
                <div className="adet-secici">
                  <button onClick={() => adetDegistir(urun.id, -1)} disabled={!sepet[urun.id]} aria-label={`${urun.ad} azalt`}>
                    −
                  </button>
                  <span>{sepet[urun.id] ?? 0}</span>
                  <button onClick={() => adetDegistir(urun.id, 1)} aria-label={`${urun.ad} artır`}>
                    +
                  </button>
                </div>
              )}
            </li>
          ))}
        </ul>
      </section>

      {musteri && (
        <aside className="sepet">
          <h2>Sepet</h2>
          {sepetKalemleri.length === 0 ? (
            <p>Sepet boş.</p>
          ) : (
            <ul>
              {sepetKalemleri.map((k) => (
                <li key={k.urun.id}>
                  {k.adet} × {k.urun.ad}
                </li>
              ))}
            </ul>
          )}
          <p>
            Tahmini toplam: <strong><Fiyat kurus={tahminiToplam} /></strong>
          </p>
          {siparisHatasi && <p className="hata">{siparisHatasi}</p>}
          <button onClick={siparisVer} disabled={gonderiliyor || sepetKalemleri.length === 0}>
            {gonderiliyor ? 'Gönderiliyor…' : 'Siparişi ver'}
          </button>
        </aside>
      )}
    </div>
  )
}
