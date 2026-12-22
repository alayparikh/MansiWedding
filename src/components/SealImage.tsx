import { useEffect, useState } from 'react'
import { getSealRelief, sealPicture } from '@/lib/seal'

export function SealImage({ monogram, className }: { monogram: string; className?: string }) {
  const [src, setSrc] = useState<string>()
  useEffect(() => {
    let live = true
    getSealRelief(monogram).then((relief) => live && setSrc(sealPicture(relief)), console.error)
    return () => { live = false }
  }, [monogram])
  return src ? <img src={src} alt="" className={className} /> : null
}
