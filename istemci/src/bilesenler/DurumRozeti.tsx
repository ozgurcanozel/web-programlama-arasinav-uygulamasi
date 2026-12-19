import type { SiparisDurumu } from '../tipler'

// Record<SiparisDurumu, ...>: yeni bir durum eklenip burası unutulursa tsc hata verir.
const ETIKETLER: Record<SiparisDurumu, string> = {
  taslak: 'Taslak',
  alindi: 'Alındı',
  hazirlaniyor: 'Hazırlanıyor',
  hazir: 'Hazır',
  teslim: 'Teslim edildi',
  iptal: 'İptal',
}

export default function DurumRozeti({ durum }: { durum: SiparisDurumu }) {
  return <span className={`rozet rozet-${durum}`}>{ETIKETLER[durum]}</span>
}
