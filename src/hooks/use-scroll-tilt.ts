import { useReducedMotion, useScroll, useSpring, useTransform } from 'motion/react'
import { useRef } from 'react'
import { springs } from '@/lib/motion-tokens'

/** Tips an element up from the page as it scrolls in, like a card being raised to face you. */
export function useScrollTilt<T extends HTMLElement>({ tilt = 38, lift = 70, depth = -160 } = {}) {
  const ref = useRef<T>(null)
  const reduce = useReducedMotion() ?? false
  const { scrollYProgress } = useScroll({ target: ref, offset: ['start end', 'center 60%'] })
  const p = useSpring(scrollYProgress, springs.scroll)
  const rotateX = useTransform(p, [0, 1], [reduce ? 0 : tilt, 0])
  const y = useTransform(p, [0, 1], [reduce ? 0 : lift, 0])
  const z = useTransform(p, [0, 1], [reduce ? 0 : depth, 0])
  return [ref, { rotateX, y, z }] as const
}
