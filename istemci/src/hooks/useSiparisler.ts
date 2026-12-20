import { useCallback, useEffect, useState } from 'react'
import { istek } from '../api/istemci'
import type { Siparis } from '../tipler'

// Siparişlerim ve Mutfak aynı listeyi ve aynı "işlem yap, kartı güncelle" mantığını kullanır.
// Sunucu kime ne döneceğine kendisi karar verir: müşteriye kendi siparişleri, personele hepsi.
// yol: sayfa/boyut/aktif sorgusuyla birlikte liste adresi; değişince liste yeniden çekilir.
export function useSiparisler(yol: string) {
  const [siparisler, setSiparisler] = useState<Siparis[]>([])
  const [yukleniyor, setYukleniyor] = useState(true)
  const [hata, setHata] = useState<string | null>(null)
  const [islemdeki, setIslemdeki] = useState<number | null>(null) // düğmesi kilitli sipariş

  // State yalnız yanıt geldikten sonra güncellenir: efekt içinden çağrılınca gereksiz ek render olmaz.
  const yenile = useCallback(
    () =>
      istek<Siparis[]>(yol)
        .then((liste) => {
          setSiparisler(liste)
          setHata(null)
        })
        .catch((e: Error) => setHata(e.message))
        .finally(() => setYukleniyor(false)),
    [yol],
  )

  useEffect(() => {
    yenile()
    // Mutfak yeni siparişi, müşteri durum değişikliğini en geç 15 sn'de görür.
    // yenile "yükleniyor"a dönmez: liste her turda kaybolup yanıp sönmez.
    const zamanlayici = setInterval(yenile, 15_000)
    return () => clearInterval(zamanlayici) // sayfadan çıkınca istek atmayı bırak
  }, [yenile])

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

  function durumDegistir(siparisId: number, durum: string) {
    return islem(siparisId, '/durum', { method: 'PATCH', body: JSON.stringify({ durum }) })
  }

  return { siparisler, yukleniyor, hata, islemdeki, yenile, islem, durumDegistir }
}
