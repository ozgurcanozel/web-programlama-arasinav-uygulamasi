import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router'
import { useKimlik } from '../hooks/useKimlik'

export default function Kayit() {
  const { kayitOl } = useKimlik()
  const navigate = useNavigate()
  const [ad, setAd] = useState('')
  const [eposta, setEposta] = useState('')
  const [sifre, setSifre] = useState('')
  const [hata, setHata] = useState<string | null>(null)
  const [gonderiliyor, setGonderiliyor] = useState(false)

  async function gonder(e: FormEvent) {
    e.preventDefault()
    setHata(null)
    setGonderiliyor(true)
    try {
      await kayitOl(ad, eposta, sifre)
      navigate('/', { replace: true })
    } catch (err) {
      setHata((err as Error).message)
    } finally {
      setGonderiliyor(false)
    }
  }

  return (
    <form className="form" onSubmit={gonder}>
      <h1>Kayıt ol</h1>
      <label>
        Ad
        <input value={ad} onChange={(e) => setAd(e.target.value)} required maxLength={100} />
      </label>
      <label>
        E-posta
        <input type="email" value={eposta} onChange={(e) => setEposta(e.target.value)} required />
      </label>
      <label>
        Şifre (en az 6 karakter)
        <input type="password" value={sifre} onChange={(e) => setSifre(e.target.value)} required minLength={6} />
      </label>
      {hata && <p className="hata">{hata}</p>}
      <button disabled={gonderiliyor}>{gonderiliyor ? 'Kaydediliyor…' : 'Kayıt ol'}</button>
      <p>
        Zaten hesabın var mı? <Link to="/giris">Giriş yap</Link>
      </p>
    </form>
  )
}
