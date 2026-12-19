import { useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'
import { useKimlik } from '../hooks/useKimlik'

export default function Giris() {
  const { girisYap } = useKimlik()
  const navigate = useNavigate()
  const konum = useLocation()
  const [eposta, setEposta] = useState('')
  const [sifre, setSifre] = useState('')
  const [hata, setHata] = useState<string | null>(null)
  const [gonderiliyor, setGonderiliyor] = useState(false)

  async function gonder(e: FormEvent) {
    e.preventDefault() // tarayıcının sayfayı yeniden yüklemesini engelle
    setHata(null)
    setGonderiliyor(true)
    try {
      await girisYap(eposta, sifre)
      navigate(konum.state?.geri ?? '/', { replace: true })
    } catch (err) {
      setHata((err as Error).message)
    } finally {
      setGonderiliyor(false)
    }
  }

  return (
    <form className="form" onSubmit={gonder}>
      <h1>Giriş</h1>
      <label>
        E-posta
        <input type="email" value={eposta} onChange={(e) => setEposta(e.target.value)} required />
      </label>
      <label>
        Şifre
        <input type="password" value={sifre} onChange={(e) => setSifre(e.target.value)} required />
      </label>
      {hata && <p className="hata">{hata}</p>}
      <button disabled={gonderiliyor}>{gonderiliyor ? 'Giriş yapılıyor…' : 'Giriş yap'}</button>
      <p>
        Hesabın yok mu? <Link to="/kayit">Kayıt ol</Link>
      </p>
    </form>
  )
}
