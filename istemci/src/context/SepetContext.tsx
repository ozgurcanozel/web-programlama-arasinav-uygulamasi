import { createContext, useEffect, useState, type ReactNode } from 'react'
import type { Urun } from '../tipler'

export interface SepetKalemi {
  urun: Urun
  adet: number
}

export interface SepetDegeri {
  kalemler: SepetKalemi[]
  toplamKurus: number // yalnız önizleme; geçerli toplamı onayda sunucu hesaplar
  adetDegistir: (urun: Urun, fark: number) => void
  sepetiTemizle: () => void
}

const SEPET_ANAHTARI = 'restoran-sepet'

function kayitliSepetiOku(): SepetKalemi[] {
  try {
    const ham = localStorage.getItem(SEPET_ANAHTARI)
    return ham ? (JSON.parse(ham) as SepetKalemi[]) : []
  } catch {
    return [] // bozuk kayıt sayfayı çökertmesin, boş sepetle başla
  }
}

export const SepetContext = createContext<SepetDegeri | null>(null)

export function SepetProvider({ children }: { children: ReactNode }) {
  // Fonksiyon parantezsiz verilir: React onu yalnız ilk render'da çağırır.
  const [kalemler, setKalemler] = useState<SepetKalemi[]>(kayitliSepetiOku)

  // Her değişiklikte kaydet: sayfa yenilense de sepet kaybolmaz.
  useEffect(() => {
    localStorage.setItem(SEPET_ANAHTARI, JSON.stringify(kalemler))
  }, [kalemler])

  function adetDegistir(urun: Urun, fark: number) {
    // Önceki state'ten türet: hızlı art arda tıklamalarda değer kaybolmaz.
    setKalemler((onceki) => {
      const mevcut = onceki.find((k) => k.urun.id === urun.id)?.adet ?? 0
      const adet = Math.min(mevcut + fark, 50) // sunucudaki üst sınırla aynı
      if (adet <= 0) return onceki.filter((k) => k.urun.id !== urun.id)
      if (mevcut === 0) return [...onceki, { urun, adet }]
      return onceki.map((k) => (k.urun.id === urun.id ? { urun, adet } : k))
    })
  }

  const toplamKurus = kalemler.reduce((t, k) => t + k.urun.fiyatKurus * k.adet, 0)

  return (
    <SepetContext.Provider value={{ kalemler, toplamKurus, adetDegistir, sepetiTemizle: () => setKalemler([]) }}>
      {children}
    </SepetContext.Provider>
  )
}
