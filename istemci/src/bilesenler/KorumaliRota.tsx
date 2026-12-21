import type { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router'
import { useKimlik } from '../hooks/useKimlik'
import type { Rol } from '../tipler'

export default function KorumaliRota({ rol, children }: { rol?: Rol; children: ReactNode }) {
  const { kullanici, hazir } = useKimlik()
  const konum = useLocation()

  // Kontrol bitmeden karar verme: yoksa yenilemede bir anlığına /giris'e atar.
  if (!hazir) return <p>Yükleniyor…</p>
  // Girişten sonra geri dönebilmek için gelinen adres state ile taşınır.
  if (!kullanici) return <Navigate to="/giris" replace state={{ geri: konum.pathname }} />
  // Yalnız bilgilendirme; asıl yetki denetimi sunucuda (403).
  if (rol && kullanici.rol !== rol) return <p className="hata">Bu sayfayı görüntüleme yetkiniz yok.</p>
  return children
}
