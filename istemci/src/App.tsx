import { NavLink, Outlet } from 'react-router'
import { useKimlik } from './hooks/useKimlik'

// Ortak yerleşim: üstte menü, altta o anki sayfa (<Outlet />).
export default function App() {
  const { kullanici, cikisYap } = useKimlik()

  return (
    <>
      <header className="ust-menu">
        <strong>Restoran</strong>
        <nav>
          {/* end: "/" yalnız tam eşleşmede aktif olsun, her sayfada değil */}
          <NavLink to="/" end>
            Menü
          </NavLink>
          {kullanici ? (
            <>
              {kullanici.rol === 'personel' ? (
                <>
                  <NavLink to="/mutfak">Mutfak</NavLink>
                  <NavLink to="/yonetim">Yönetim</NavLink>
                </>
              ) : (
                <NavLink to="/siparislerim">Siparişlerim</NavLink>
              )}
              <NavLink to="/rezervasyonlar">Rezervasyonlar</NavLink>
              <span>
                {kullanici.ad} ({kullanici.rol})
              </span>
              <button className="bag-dugme" onClick={cikisYap}>
                Çıkış
              </button>
            </>
          ) : (
            <>
              <NavLink to="/giris">Giriş</NavLink>
              <NavLink to="/kayit">Kayıt</NavLink>
            </>
          )}
        </nav>
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}
