import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { istek } from '../api/istemci'
import Fiyat from '../bilesenler/Fiyat'
import { useKimlik } from '../hooks/useKimlik'
import { useSepet } from '../hooks/useSepet'
import type { Kategori, Siparis } from '../tipler'

export default function Menu() {
  const [menu, setMenu] = useState<Kategori[]>([])
  const [hata, setHata] = useState<string | null>(null)
  const [yukleniyor, setYukleniyor] = useState(true)
  const { kullanici } = useKimlik()
  const navigate = useNavigate()
  const { kalemler, toplamKurus, adetDegistir, sepetiTemizle } = useSepet()
  const [gonderiliyor, setGonderiliyor] = useState(false)
  const [siparisHatasi, setSiparisHatasi] = useState<string | null>(null)

  useEffect(() => {
    istek<Kategori[]>('/menu')
      .then(setMenu)
      .catch((e: Error) => setHata(e.message))
      .finally(() => setYukleniyor(false))
  }, [])

  const musteri = kullanici?.rol === 'musteri'
  const urunler = menu.flatMap((k) => k.urunler)
  const sepettekiAdet = new Map(kalemler.map((k) => [k.urun.id, k.adet]))
  // Sepet localStorage'dan geldiği için ürün o arada tükenmiş olabilir: güncel menüyle karşılaştır.
  const guncelUrun = new Map(urunler.map((u) => [u.id, u]))
  const tukenenler = kalemler.filter((k) => guncelUrun.get(k.urun.id)?.aktif === false)

  async function siparisVer() {
    setGonderiliyor(true)
    setSiparisHatasi(null)
    let taslak: Siparis | null = null
    try {
      // 1) Boş taslak, 2) kalemler (fiyat YOK: yalnız ürün ve adet), 3) onay.
      taslak = await istek<Siparis>('/siparisler', { method: 'POST', body: '{}' })
      const siparisId = taslak.id
      await Promise.all(
        kalemler.map((k) =>
          istek(`/siparisler/${siparisId}/kalemler`, {
            method: 'POST',
            body: JSON.stringify({ urunId: k.urun.id, adet: k.adet }),
          }),
        ),
      )
      sepetiTemizle() // kalemler sunucuda, sepet artık orada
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
    <>
      <header className="karsilama">
        <div>
          <h1>Menü</h1>
          <p>
            {kullanici ? (
              'Çorbadan tatlıya günün lezzetleri.'
            ) : (
              <>
                Sipariş vermek için <Link to="/giris">giriş yap</Link>.
              </>
            )}
          </p>
          {kullanici?.rol !== 'personel' && (
            <Link to="/rezervasyonlar" className="dugme">
              Masa ayırt
            </Link>
          )}
        </div>
        {/* Yalnız süs: ekran okuyucu atlasın diye aria-hidden. */}
        <svg viewBox="0 0 240 160" aria-hidden="true">
          <circle cx="120" cy="80" r="66" />
          <circle cx="120" cy="80" r="44" />
          <path d="M22 22v26a12 12 0 0 0 24 0V22M34 22v116M212 138V22c-18 10-22 36-18 58h18" />
        </svg>
      </header>
      <nav className="kategoriler" aria-label="Kategoriler">
        {menu.map((kategori) => (
          <a key={kategori.id} href={`#kategori-${kategori.id}`}>
            {kategori.ad}
          </a>
        ))}
      </nav>
      <div className={musteri ? 'menu-duzen' : undefined}>
        <section>
          {menu.map((kategori) => (
            <div key={kategori.id}>
              <h2 id={`kategori-${kategori.id}`}>{kategori.ad}</h2>
              {kategori.urunler.length === 0 ? (
                <p>Bu kategoride henüz ürün yok.</p>
              ) : (
                <ul className="urun-listesi">
                  {kategori.urunler.map((urun) => (
                    // Tükenmiş ürün gizlenmez: soluk görünür, sepete eklenemez (sunucu da reddeder).
                    <li key={urun.id} className={urun.aktif ? 'kart' : 'kart soluk'}>
                      <span>{urun.ad}</span>
                      <strong>{urun.aktif ? <Fiyat kurus={urun.fiyatKurus} /> : 'Tükendi'}</strong>
                      {urun.aciklama && <small>{urun.aciklama}</small>}
                      {musteri && (
                        <div className="adet-secici">
                          <button onClick={() => adetDegistir(urun, -1)} disabled={!sepettekiAdet.has(urun.id)} aria-label={`${urun.ad} azalt`}>
                            −
                          </button>
                          <span>{sepettekiAdet.get(urun.id) ?? 0}</span>
                          <button onClick={() => adetDegistir(urun, 1)} disabled={!urun.aktif} aria-label={`${urun.ad} artır`}>
                            +
                          </button>
                        </div>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          ))}
        </section>

        {musteri && (
          <aside className="sepet">
            <h2>Sepet</h2>
            {kalemler.length === 0 ? (
              <p>Sepetin boş. Beğendiğin ürünün + düğmesine basarak başla.</p>
            ) : (
              <ul className="kalemler">
                {kalemler.map((k) => (
                  <li key={k.urun.id}>
                    <span>
                      {k.adet} × {k.urun.ad}
                    </span>
                    <span>
                      <Fiyat kurus={k.urun.fiyatKurus * k.adet} />
                    </span>
                  </li>
                ))}
              </ul>
            )}
            <p className="sepet-toplam">
              Tahmini toplam <strong><Fiyat kurus={toplamKurus} /></strong>
            </p>
            {tukenenler.length > 0 && (
              <p className="hata">Tükenen ürünleri sepetten çıkarın: {tukenenler.map((k) => k.urun.ad).join(', ')}</p>
            )}
            {siparisHatasi && <p className="hata">{siparisHatasi}</p>}
            <button onClick={siparisVer} disabled={gonderiliyor || kalemler.length === 0 || tukenenler.length > 0}>
              {gonderiliyor ? 'Gönderiliyor…' : 'Siparişi ver'}
            </button>
          </aside>
        )}
      </div>
    </>
  )
}
