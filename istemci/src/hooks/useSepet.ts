import { useContext } from 'react'
import { SepetContext } from '../context/SepetContext'

export function useSepet() {
  const deger = useContext(SepetContext)
  if (deger === null) throw new Error('useSepet, SepetProvider içinde kullanılmalı')
  return deger
}
