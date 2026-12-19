// Para her yerde kuruş (tam sayı) olarak taşınır; TL'ye yalnız ekranda çevrilir.
export default function Fiyat({ kurus }: { kurus: number }) {
  return <>{(kurus / 100).toLocaleString('tr-TR', { style: 'currency', currency: 'TRY' })}</>
}
