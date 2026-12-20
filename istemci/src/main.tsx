import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router'
import './index.css'
import App from './App.tsx'
import KorumaliRota from './bilesenler/KorumaliRota.tsx'
import { KimlikProvider } from './context/KimlikContext.tsx'
import { SepetProvider } from './context/SepetContext.tsx'
import Giris from './sayfalar/Giris.tsx'
import Kayit from './sayfalar/Kayit.tsx'
import Menu from './sayfalar/Menu.tsx'
import Mutfak from './sayfalar/Mutfak.tsx'
import Rezervasyonlar from './sayfalar/Rezervasyonlar.tsx'
import Siparislerim from './sayfalar/Siparislerim.tsx'
import Yonetim from './sayfalar/Yonetim.tsx'

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: <Menu /> },
      { path: 'giris', element: <Giris /> },
      { path: 'kayit', element: <Kayit /> },
      {
        path: 'siparislerim',
        element: (
          <KorumaliRota>
            <Siparislerim />
          </KorumaliRota>
        ),
      },
      {
        path: 'rezervasyonlar',
        element: (
          <KorumaliRota>
            <Rezervasyonlar />
          </KorumaliRota>
        ),
      },
      {
        path: 'mutfak',
        element: (
          <KorumaliRota rol="personel">
            <Mutfak />
          </KorumaliRota>
        ),
      },
      {
        path: 'yonetim',
        element: (
          <KorumaliRota rol="personel">
            <Yonetim />
          </KorumaliRota>
        ),
      },
    ],
  },
])

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <KimlikProvider>
      <SepetProvider>
        <RouterProvider router={router} />
      </SepetProvider>
    </KimlikProvider>
  </StrictMode>,
)
