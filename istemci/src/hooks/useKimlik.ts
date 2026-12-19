import { useContext } from 'react'
import { KimlikContext } from '../context/KimlikContext'

export function useKimlik() {
  const deger = useContext(KimlikContext)
  if (deger === null) throw new Error('useKimlik, KimlikProvider içinde kullanılmalı')
  return deger
}
