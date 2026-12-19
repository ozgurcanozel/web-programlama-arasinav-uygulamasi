import { useEffect, useState } from 'react'
import { istek } from '../api/istemci'
import type { Urun } from '../tipler'

// Menü ve Siparişlerim sayfaları aynı listeye ihtiyaç duyar; çekme mantığı tek yerde.
export function useUrunler() {
  const [urunler, setUrunler] = useState<Urun[]>([])
  const [hata, setHata] = useState<string | null>(null)
  const [yukleniyor, setYukleniyor] = useState(true)

  useEffect(() => {
    istek<Urun[]>('/urunler')
      .then(setUrunler)
      .catch((e: Error) => setHata(e.message))
      .finally(() => setYukleniyor(false))
  }, [])

  return { urunler, hata, yukleniyor }
}
