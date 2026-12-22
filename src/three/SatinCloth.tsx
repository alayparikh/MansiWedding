import { useMemo } from 'react'
import type { Vector3 } from 'three'
import { lerp, smoothstep } from '@/lib/utils'
import type { IntroMaterials } from './materials'
import { Sheet, type Shape } from './Sheet'
import { ramp } from './timeline'

export const BAND_Y = 0

/** How far the inner edge has been pulled from the centre, at height y. */
export function pulled(y: number, t: number, half: number) {
  const o = ramp.part(t)
  const reach = half * 1.08 * smoothstep(0, 0.85, o)
  const tall = lerp(0.9, 14, o ** 1.5)
  return reach * Math.max(0, 1 - Math.abs(y - BAND_Y) / tall) ** 1.3 * (1 + 0.05 * o * Math.sin(y * 2.1 + 0.6)) + half * 1.5 * smoothstep(0.6, 1, o)
}

/** The satin wrap: two halves that open as a growing diamond, gathered at the ribbon. */
export function SatinCloth({ width, materials }: { width: number; materials: IntroMaterials }) {
  const half = width / 2 + 0.7
  const mapping = useMemo(() => (_u: number, _v: number, p: Vector3): [number, number] => [p.x / width + 0.5, p.y / 10 + 0.5], [width])
  const shapes = useMemo(() => [-1, 1].map((side): Shape => (u, v, t, out) => {
    // Points crowd toward the inner edge, where the folds are.
    const a = side < 0 ? (1 - u) ** 1.5 : u ** 1.5
    const y0 = (v - 0.5) * 12
    const dy = y0 - BAND_Y
    const edge = pulled(y0, t, half)
    const tight = Math.min(1, edge / half)
    const gather = smoothstep(0, 0.25, ramp.part(t))
    const x = edge < half ? edge + a * (half - edge) : edge + a * 0.4
    const y = BAND_Y + dy * (1 - 0.55 * gather * Math.exp(-a * 3) * Math.exp(-((dy / 1.6) ** 2)))
    // Creases radiate from the gathered point; pleats stack up as the cloth is pushed aside.
    const angle = Math.atan2(dy, 0.5 + a * half)
    const fan = Math.sin(angle * 19 + 1.7 * Math.sin(angle * 5)) * Math.exp(-Math.abs(dy) / (2.2 + tight * 6))
    const pleat = Math.sin(a * 17 + dy * 0.45 + 1.4 * Math.sin(a * 6 + dy * 0.7))
    const roll = Math.exp(-a * 14)
    out.set(side * x, y, tight * (0.15 * fan + 0.17 * pleat * (1 - roll)) + gather * Math.min(1, tight * 4) * 0.24 * roll)
  }), [half])

  return shapes.map((shape, i) => (
    <Sheet key={i} grid={[72, 96]} shape={shape} mapping={mapping} shade={0.62} material={materials.cloth} shownWhen={(t) => ramp.part(t) < 1} castShadow />
  ))
}
