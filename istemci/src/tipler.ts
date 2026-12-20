// Sunucudaki Pydantic Çıktı şemalarının TypeScript karşılıkları (alan adları camelCase).

export type Rol = 'musteri' | 'personel'

export interface Kullanici {
  id: number
  ad: string
  eposta: string
  rol: Rol
}

export interface Urun {
  id: number
  kategoriId: number
  ad: string
  aciklama: string
  fiyatKurus: number
  aktif: boolean // false = tükendi
}

// GET /menu: kategoriler, içlerinde ürünleri ile.
export interface Kategori {
  id: number
  ad: string
  urunler: Urun[]
}

export interface Masa {
  id: number
  numara: number
  kapasite: number
}

export type SiparisDurumu = 'taslak' | 'alindi' | 'hazirlaniyor' | 'hazir' | 'teslim' | 'iptal'

export interface Kalem {
  id: number
  urunId: number
  adet: number
  birimFiyatKurus: number | null // onaya kadar null
}

export interface Siparis {
  id: number
  kullaniciId: number
  durum: SiparisDurumu
  toplamKurus: number | null // onaya kadar null
  olusturmaZamani: string // JSON'da tarih metin olarak gelir
  kalemler: Kalem[]
}

export const SAAT_DILIMLERI = ['12:00', '13:30', '19:00', '20:30'] as const
export type SaatDilimi = (typeof SAAT_DILIMLERI)[number]

export interface Rezervasyon {
  id: number
  kullaniciId: number
  masaId: number
  tarih: string // "2027-01-05"
  saatDilimi: SaatDilimi
  kisiSayisi: number
  durum: 'aktif' | 'iptal'
}
