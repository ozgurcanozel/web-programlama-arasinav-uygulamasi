import { Link, NavLink, Outlet } from 'react-router'
import { useKimlik } from './hooks/useKimlik'
import { useSepet } from './hooks/useSepet'

// Ortak yerleşim: üstte menü, altta o anki sayfa (<Outlet />).
export default function App() {
  const { kullanici, cikisYap } = useKimlik()
  const { sepetiTemizle } = useSepet()

  return (
    <>
      <header className="ust-menu">
        <Link to="/" className="marka">
          <img src="/favicon.svg" alt="" width="32" height="32" />
          Restoran
        </Link>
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
              <span className="kullanici">
                {kullanici.ad}
                <small>{kullanici.rol === 'personel' ? 'Personel' : 'Müşteri'}</small>
              </span>
              {/* Sepet tarayıcıda durur: çıkışta temizle ki sonraki kullanıcı görmesin. */}
              <button
                className="bag-dugme"
                onClick={() => {
                  sepetiTemizle()
                  cikisYap()
                }}
              >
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
      <footer className="alt-bilgi">Restoran Sipariş ve Masa Rezervasyonu · IST4017 dönem projesi</footer>
    </>
  )
}
