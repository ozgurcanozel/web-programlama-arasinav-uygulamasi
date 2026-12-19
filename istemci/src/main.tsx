import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router'
import './index.css'
import App from './App.tsx'
import { KimlikProvider } from './context/KimlikContext.tsx'
import Giris from './sayfalar/Giris.tsx'
import Kayit from './sayfalar/Kayit.tsx'
import Menu from './sayfalar/Menu.tsx'

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: <Menu /> },
      { path: 'giris', element: <Giris /> },
      { path: 'kayit', element: <Kayit /> },
    ],
  },
])

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <KimlikProvider>
      <RouterProvider router={router} />
    </KimlikProvider>
  </StrictMode>,
)
