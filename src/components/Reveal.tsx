import { motion } from 'motion/react'
import type { ReactNode } from 'react'
import { useSafeMotion } from '@/hooks/use-reduced-motion'
import { motionTokens } from '@/lib/motion-tokens'

/** Fades content up the first time it scrolls into view. */
export function Reveal({ children, delay = 0, className }: { children: ReactNode; delay?: number; className?: string }) {
  const safe = useSafeMotion()
  return (
    <motion.div
      className={className}
      initial={safe.initial}
      whileInView={safe.animate}
      viewport={{ once: true, margin: '-60px' }}
      transition={{ duration: safe.duration, delay: safe.reduce ? 0 : delay, ease: motionTokens.easing.smooth }}
    >
      {children}
    </motion.div>
  )
}
