import type { ReactNode } from 'react'
import type { Siparis } from '../tipler'
import DurumRozeti from './DurumRozeti'
import Fiyat from './Fiyat'

interface Props {
  siparis: Siparis
  urunAdi: Map<number, string>
  children?: ReactNode // işlem düğmeleri: sayfaya göre değişir (müşteri iptal eder, mutfak ilerletir)
}

export default function SiparisKarti({ siparis, urunAdi, children }: Props) {
  return (
    <li className="siparis-karti">
      <header>
        <strong>Sipariş #{siparis.id}</strong>
        <DurumRozeti durum={siparis.durum} />
      </header>
      <small>{new Date(siparis.olusturmaZamani).toLocaleString('tr-TR')}</small>
      <ul>
        {siparis.kalemler.map((k) => (
          <li key={k.id}>
            {/* Pasif ürünler /urunler'de yoktur; adı bulunamazsa id gösterilir. */}
            {k.adet} × {urunAdi.get(k.urunId) ?? `Ürün #${k.urunId}`}
            {k.birimFiyatKurus !== null && (
              <> — <Fiyat kurus={k.birimFiyatKurus} /></>
            )}
          </li>
        ))}
      </ul>
      <footer>
        <span>
          Toplam:{' '}
          {siparis.toplamKurus === null ? 'onay bekliyor' : <strong><Fiyat kurus={siparis.toplamKurus} /></strong>}
        </span>
        <div className="dugmeler">{children}</div>
      </footer>
    </li>
  )
}
