import { createContext, useContext, type RefObject } from 'react'
import { smoothstep } from '@/lib/utils'

/**
 * The whole opening is a function of one clock, in seconds since the tap.
 * Every moving part reads these ramps, so timing is tuned here only.
 */
export const ramp = {
  flap: (t: number) => smoothstep(0.05, 3.7, t),
  drop: (t: number) => smoothstep(1.6, 4.2, t),
  inside: (t: number) => smoothstep(0.1, 0.9, t) * (1 - smoothstep(2.6, 4.2, t)),
  loops: (t: number) => 1 - smoothstep(4.9, 6.3, t),
  rightTail: (t: number) => 1 - smoothstep(4.8, 5.9, t),
  leftTail: (t: number) => 1 - smoothstep(5.5, 6.7, t),
  knot: (t: number) => 1 - smoothstep(6.4, 6.9, t),
  part: (t: number) => smoothstep(6.6, 10, t),
}
export const REVEAL_TEXT_AT = 8.9
export const INTRO_LENGTH = 10.1

export const ClockContext = createContext<RefObject<number> | null>(null)
export function useClock() {
  const clock = useContext(ClockContext)
  if (!clock) throw new Error('useClock must be used inside IntroScene')
  return clock
}

/** World units: the screen is always 10 tall at z = 0; width follows the aspect ratio. */
export const VIEW_HEIGHT = 10
export const FOV = 30
export const CAMERA_Z = VIEW_HEIGHT / 2 / Math.tan((FOV * Math.PI) / 360)
