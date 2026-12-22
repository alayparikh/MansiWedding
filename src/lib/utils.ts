import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export const cn = (...inputs: ClassValue[]) => twMerge(clsx(inputs))
export const clamp01 = (n: number) => Math.min(1, Math.max(0, n))
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t
/** Smooth 0 to 1 ramp as `x` moves from `a` to `b`. */
export const smoothstep = (a: number, b: number, x: number) => {
  const t = clamp01((x - a) / (b - a))
  return t * t * (3 - 2 * t)
}
