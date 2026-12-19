import { createContext, useEffect, useState, type ReactNode } from 'react'
import { ApiHatasi, istek, tokenOku, tokenYaz } from '../api/istemci'
import type { Kullanici } from '../tipler'

export interface KimlikDegeri {
  kullanici: Kullanici | null
  hazir: boolean // açılıştaki /auth/ben kontrolü bitti mi
  girisYap: (eposta: string, sifre: string) => Promise<void>
  kayitOl: (ad: string, eposta: string, sifre: string) => Promise<void>
  cikisYap: () => void
}

export const KimlikContext = createContext<KimlikDegeri | null>(null)

export function KimlikProvider({ children }: { children: ReactNode }) {
  const [kullanici, setKullanici] = useState<Kullanici | null>(null)
  // Token yoksa kontrol edilecek bir şey yok: baştan hazır.
  const [hazir, setHazir] = useState(() => tokenOku() === null)

  useEffect(() => {
    if (tokenOku() === null) return
    istek<Kullanici>('/auth/ben')
      .then(setKullanici)
      .catch((e) => {
        // Yalnız 401'de (süresi dolmuş / bozuk token) çıkış yap; ağ hatasında token kalsın.
        if (e instanceof ApiHatasi && e.durumKodu === 401) tokenYaz(null)
      })
      .finally(() => setHazir(true))
  }, [])

  async function girisYap(eposta: string, sifre: string) {
    // OAuth2 password akışı form-encoded ister; alan adı "username".
    const govde = new URLSearchParams({ username: eposta, password: sifre })
    const yanit = await istek<{ access_token: string }>('/auth/token', { method: 'POST', body: govde })
    tokenYaz(yanit.access_token)
    setKullanici(await istek<Kullanici>('/auth/ben'))
  }

  async function kayitOl(ad: string, eposta: string, sifre: string) {
    await istek<Kullanici>('/auth/kayit', { method: 'POST', body: JSON.stringify({ ad, eposta, sifre }) })
    await girisYap(eposta, sifre)
  }

  function cikisYap() {
    tokenYaz(null)
    setKullanici(null)
  }

  return (
    <KimlikContext.Provider value={{ kullanici, hazir, girisYap, kayitOl, cikisYap }}>
      {children}
    </KimlikContext.Provider>
  )
}
