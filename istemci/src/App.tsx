import { NavLink, Outlet } from 'react-router'

// Ortak yerleşim: üstte menü, altta o anki sayfa (<Outlet />).
export default function App() {
  return (
    <>
      <header className="ust-menu">
        <strong>Restoran</strong>
        <nav>
          <NavLink to="/">Menü</NavLink>
        </nav>
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}
