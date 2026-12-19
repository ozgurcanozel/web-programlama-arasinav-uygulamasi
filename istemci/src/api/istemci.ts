const TOKEN_ANAHTARI = 'token'

export class ApiHatasi extends Error {
  durumKodu: number

  constructor(durumKodu: number, mesaj: string) {
    super(mesaj)
    this.durumKodu = durumKodu
  }
}

export function tokenOku(): string | null {
  return localStorage.getItem(TOKEN_ANAHTARI)
}

export function tokenYaz(token: string | null): void {
  if (token) localStorage.setItem(TOKEN_ANAHTARI, token)
  else localStorage.removeItem(TOKEN_ANAHTARI)
}

// Tüm sunucu çağrıları buradan geçer: token ekleme ve hata ayrıştırma tek yerde.
export async function istek<T>(yol: string, secenekler: RequestInit = {}): Promise<T> {
  const basliklar = new Headers(secenekler.headers)
  const token = tokenOku()
  if (token) basliklar.set('Authorization', `Bearer ${token}`)
  // String gövde = JSON.stringify ile hazırlanmış JSON. Form gövdesi (URLSearchParams) kendi başlığını belirler.
  if (typeof secenekler.body === 'string') basliklar.set('Content-Type', 'application/json')

  const yanit = await fetch(`/api${yol}`, { ...secenekler, headers: basliklar })
  const govde = yanit.status === 204 ? null : await yanit.json().catch(() => null)

  if (!yanit.ok) {
    // FastAPI hatası: {"detail": "..."}; 422'de detail bir dizi olur, ilk mesajı alıyoruz.
    const detay = govde?.detail
    const mesaj = Array.isArray(detay) ? detay[0]?.msg : detay
    throw new ApiHatasi(yanit.status, mesaj ?? `Sunucu hatası (${yanit.status})`)
  }
  return govde as T
}
