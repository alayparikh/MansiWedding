import { useCallback, useEffect, useRef, useState, type PointerEvent, type ReactNode } from 'react'
import { Button } from '@/components/ui/button'
import { useSize } from '@/hooks/use-size'
import { cn } from '@/lib/utils'

/** Share of the cover that must be rubbed away before the rest clears itself. */
const CLEAR_AT = 0.55
const BRUSH = 0.24

function paintCover(canvas: HTMLCanvasElement, width: number, height: number) {
  const dpr = Math.min(2, window.devicePixelRatio)
  canvas.width = width * dpr
  canvas.height = height * dpr
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  if (!ctx) return
  ctx.scale(dpr, dpr)
  const g = ctx.createLinearGradient(0, 0, width, height)
  g.addColorStop(0, '#fffafd')
  g.addColorStop(0.5, '#fbeaf6')
  g.addColorStop(1, '#f1e6fb')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, width, height)
  ctx.fillStyle = '#5a4a5c'
  ctx.textAlign = 'center'
  ctx.font = `${width * 0.155}px "Pinyon Script"`
  ctx.fillText('Scratch', width / 2, height * 0.48)
  ctx.fillText('to reveal', width / 2, height * 0.58)
}

export function ScratchCard({ children }: { children: ReactNode }) {
  const [box, { width, height }] = useSize<HTMLDivElement>()
  const canvas = useRef<HTMLCanvasElement>(null)
  const last = useRef<{ x: number; y: number } | null>(null)
  const [cleared, setCleared] = useState(false)

  useEffect(() => {
    if (!width || cleared) return
    let live = true
    document.fonts.load('40px "Pinyon Script"').finally(() => {
      if (live && canvas.current) paintCover(canvas.current, width, height)
    })
    return () => { live = false }
  }, [width, height, cleared])

  const checkCleared = useCallback(() => {
    const el = canvas.current
    const ctx = el?.getContext('2d')
    if (!el || !ctx || !el.width) return
    const { data } = ctx.getImageData(0, 0, el.width, el.height)
    let gone = 0, total = 0
    for (let y = 0; y < el.height; y += 12) for (let x = 0; x < el.width; x += 12) {
      // Only the visible oval counts.
      if (Math.hypot((x / el.width) * 2 - 1, (y / el.height) * 2 - 1) > 1) continue
      total++
      if (data[(y * el.width + x) * 4 + 3] < 60) gone++
    }
    if (gone / total > CLEAR_AT) setCleared(true)
  }, [])

  const scratch = (e: PointerEvent<HTMLCanvasElement>) => {
    const ctx = e.currentTarget.getContext('2d')
    if (!ctx || !last.current) return
    const rect = e.currentTarget.getBoundingClientRect()
    const to = { x: ((e.clientX - rect.left) / rect.width) * width, y: ((e.clientY - rect.top) / rect.height) * height }
    ctx.globalCompositeOperation = 'destination-out'
    ctx.lineWidth = width * BRUSH
    ctx.lineCap = 'round'
    ctx.beginPath()
    ctx.moveTo(last.current.x, last.current.y)
    ctx.lineTo(to.x, to.y)
    ctx.stroke()
    last.current = to
  }
  const start = (e: PointerEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    e.currentTarget.setPointerCapture(e.pointerId)
    last.current = { x: ((e.clientX - rect.left) / rect.width) * width, y: ((e.clientY - rect.top) / rect.height) * height }
    scratch(e)
  }
  const stop = () => {
    if (!last.current) return
    last.current = null
    checkCleared()
  }

  return (
    <div className="flex flex-col items-center gap-6">
      <div className="rounded-[50%] bg-linear-150 from-[#fffaf2] via-[#ecd6c4] to-[#fff6ee] p-[5px] shadow-[0_10px_30px_rgb(120_80_120/0.35)]">
        <div className="rounded-[50%] border border-[#cfae9c] bg-[#fff7f0] p-[5px]">
          <div ref={box} className="relative h-[min(72vw,360px)] w-[min(50vw,250px)] overflow-hidden rounded-[50%]">
            <div className="absolute inset-0" aria-hidden={!cleared}>{children}</div>
            <canvas
              ref={canvas}
              aria-hidden
              onPointerDown={start}
              onPointerMove={scratch}
              onPointerUp={stop}
              onPointerCancel={stop}
              className={cn('absolute inset-0 size-full cursor-grab touch-none transition-opacity duration-700 active:cursor-grabbing', cleared && 'pointer-events-none opacity-0')}
            />
          </div>
        </div>
      </div>
      <Button variant="pill" onClick={() => setCleared(true)} disabled={cleared} className={cn('transition-opacity', cleared && 'opacity-0!')}>
        Reveal photo
      </Button>
    </div>
  )
}
