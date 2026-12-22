import { useReducedMotion } from 'motion/react'
import { motionTokens } from '@/lib/motion-tokens'

/** Enter animation that drops all movement when the visitor prefers reduced motion. */
export function useSafeMotion(distance: number = motionTokens.distance.lg) {
  const reduce = useReducedMotion() ?? false
  return {
    reduce,
    initial: { opacity: 0, y: reduce ? 0 : distance },
    animate: { opacity: 1, y: 0 },
    duration: reduce ? motionTokens.duration.fast : motionTokens.duration.crawl,
  }
}
