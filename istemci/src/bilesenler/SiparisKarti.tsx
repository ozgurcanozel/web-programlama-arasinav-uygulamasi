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
      <ul className="kalemler">
        {siparis.kalemler.map((k) => (
          <li key={k.id}>
            {/* Ürün listesi henüz yüklenmediyse ad yerine id gösterilir. */}
            <span>
              {k.adet} × {urunAdi.get(k.urunId) ?? `Ürün #${k.urunId}`}
            </span>
            {k.birimFiyatKurus !== null && (
              <span>
                <Fiyat kurus={k.birimFiyatKurus * k.adet} />
              </span>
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
