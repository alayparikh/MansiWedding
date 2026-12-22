import { useEffect, useState } from 'react'
import { formatFor, type Format } from '@/lib/art'

const read = () => formatFor(window.innerWidth / window.innerHeight)

/** Composition that suits the current screen shape. */
export function useFormat(): Format {
  const [format, setFormat] = useState(read)
  useEffect(() => {
    const update = () => setFormat(read())
    window.addEventListener('resize', update)
    return () => window.removeEventListener('resize', update)
  }, [])
  return format
}
