import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { DoubleSide, PlaneGeometry, SRGBColorSpace, Texture, type Mesh } from 'three'
import { BOW, bowFrame } from '@/lib/art'
import { clamp01 } from '@/lib/utils'
import type { IntroMaterials } from './materials'
import { BAND_Y, pulled } from './SatinCloth'
import { Sheet, type Shape } from './Sheet'
import { ramp, useClock } from './timeline'

/** Pictures decoded ahead of the one on screen. */
const AHEAD = 5
const BAND_SLOPE = 0.22

/** One half of the band around the card, gathered at the knot and pulled aside with the cloth. */
const band = (side: number, half: number, k: number): Shape => (u, v, t, out) => {
  const a = side < 0 ? 1 - u : u
  const s = v * 2 - 1
  const inner = pulled(BAND_Y, t, half)
  const slack = clamp01(inner / half)
  const x = inner + a * Math.max(0.5, half - inner)
  const pleat = Math.sin(s * 11 + a * 3) * slack * 0.12
  out.set(side * x, BAND_Y + side * a * BAND_SLOPE * k + s * k * (1 + 0.25 * slack * a), 0.3 + pleat)
}

const decode = (blob: Blob) => createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })

/** Plays the rendered bow, downloading everything early but decoding only what is about to show. */
function Bow({ scale, onLoaded }: { scale: number; onLoaded: () => void }) {
  const clock = useClock()
  const mesh = useRef<Mesh>(null)
  const texture = useMemo(() => {
    const t = new Texture()
    t.colorSpace = SRGBColorSpace
    t.flipY = false
    t.generateMipmaps = false
    t.minFilter = t.magFilter
    return t
  }, [])
  const geometry = useMemo(() => {
    const g = new PlaneGeometry(BOW.width, BOW.height)
    // Bitmaps start at the top left.
    const uv = g.getAttribute('uv')
    for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i))
    return g
  }, [])
  const film = useRef({ blobs: [] as (Blob | undefined)[], bitmaps: new Map<number, ImageBitmap | null>(), shown: -1 })

  useEffect(() => {
    const abort = new AbortController()
    const { blobs, bitmaps } = film.current
    const load = async (i: number) => {
      const response = await fetch(bowFrame(i), { signal: abort.signal })
      if (!response.ok) throw new Error(`Bow picture ${i} failed to load (${response.status})`)
      blobs[i] = await response.blob()
    }
    const report = (error: unknown) => { if (!abort.signal.aborted) console.error(error) }
    load(0).catch(report).finally(() => {
      if (abort.signal.aborted) return
      onLoaded()
      for (let i = 1; i < BOW.count; i++) load(i).catch(report)
    })
    return () => {
      abort.abort()
      bitmaps.forEach((b) => b?.close())
      bitmaps.clear()
    }
  }, [onLoaded])
  useEffect(() => () => { texture.dispose(); geometry.dispose() }, [texture, geometry])

  useFrame(() => {
    if (!mesh.current) return
    const { blobs, bitmaps } = film.current
    const p = (clock.current - BOW.start) / (BOW.end - BOW.start)
    const now = Math.round(clamp01(p) * (BOW.count - 1))
    mesh.current.visible = film.current.shown >= 0 && p < 1

    for (let i = now; i <= Math.min(BOW.count - 1, now + AHEAD); i++) {
      const blob = blobs[i]
      if (!blob || bitmaps.has(i)) continue
      bitmaps.set(i, null)
      decode(blob).then((bitmap) => {
        if (bitmaps.has(i)) bitmaps.set(i, bitmap)
        else bitmap.close()
      }, console.error)
    }
    const ready = bitmaps.get(now)
    if (ready && film.current.shown !== now) {
      const old = film.current.shown
      texture.image = ready
      texture.needsUpdate = true
      film.current.shown = now
      if (old >= 0) { bitmaps.get(old)?.close(); bitmaps.delete(old) }
    }
    for (const [i, bitmap] of bitmaps) {
      if (i < now && i !== film.current.shown) { bitmap?.close(); bitmaps.delete(i) }
    }
  })

  return (
    <mesh ref={mesh} geometry={geometry} position={[0, BAND_Y + BOW.centerY * scale, 0.42]} scale={scale} renderOrder={3} visible={false}>
      <meshBasicMaterial map={texture} transparent depthWrite={false} toneMapped={false} side={DoubleSide} />
    </mesh>
  )
}

export function Ribbon({ width, materials, onLoaded }: { width: number; materials: IntroMaterials; onLoaded: () => void }) {
  const half = width / 2 + 0.7
  const wide = width > 8
  const k = wide ? 1.3 : 1
  const bands = useMemo(() => [-1, 1].map((side) => band(side, half, k)), [half, k])
  const mappings = useMemo(() => {
    const reach = Math.min(1, half / ((wide ? 9 : 3.3) * k))
    return [-1, 1].map((side) => (u: number, v: number): [number, number] => [(side < 0 ? 1 - u : u) * reach, v])
  }, [half, k, wide])

  return (
    <>
      {bands.map((shape, i) => (
        <Sheet key={i} grid={[30, 48]} shape={shape} mapping={mappings[i]} shade={0.5} material={materials.band} shownWhen={(t) => ramp.part(t) < 1} renderOrder={2} />
      ))}
      <Bow scale={k} onLoaded={onLoaded} />
    </>
  )
}
