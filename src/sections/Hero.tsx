import { motion, useReducedMotion, useScroll, useTransform } from 'motion/react'
import { useRef, type ReactNode } from 'react'
import { wedding } from '@/config/wedding'
import { useFormat } from '@/hooks/use-format'
import { useSafeMotion } from '@/hooks/use-reduced-motion'
import { art } from '@/lib/art'
import { motionTokens } from '@/lib/motion-tokens'

/** Width of the text, inside the frame drawn on each card. */
const TEXT_WIDTH = { phone: 'w-[58%]', tablet: 'w-[50%]', wide: 'w-[30%]' }

export function Hero({ revealed }: { revealed: boolean }) {
  const section = useRef<HTMLElement>(null)
  const format = useFormat()
  const reduce = useReducedMotion() ?? false
  const safe = useSafeMotion(motionTokens.distance.md)
  const { scrollYProgress } = useScroll({ target: section, offset: ['start start', 'end start'] })
  const to = (n: number) => (reduce ? 0 : n)
  const cardZ = useTransform(scrollYProgress, [0, 1], [0, to(160)])
  const cardY = useTransform(scrollYProgress, [0, 1], ['0%', reduce ? '0%' : '14%'])
  const textTilt = useTransform(scrollYProgress, [0, 1], [0, to(28)])
  const textZ = useTransform(scrollYProgress, [0, 1], [0, to(-160)])

  const line = (i: number, children: ReactNode) => (
    <motion.div
      initial={safe.initial}
      animate={revealed ? safe.animate : safe.initial}
      transition={{ duration: reduce ? safe.duration : motionTokens.duration.story, delay: reduce ? 0 : i * motionTokens.stagger, ease: motionTokens.easing.smooth }}
    >
      {children}
    </motion.div>
  )

  return (
    <section ref={section} className="scene-3d relative grid h-svh place-items-center overflow-hidden bg-page">
      <motion.img src={art(`card-${format}`)} alt="" fetchPriority="high" className="absolute inset-0 size-full object-fill" style={{ z: cardZ, y: cardY }} />
      <motion.div className={`relative flex flex-col items-center gap-[2.4svh] text-center text-plum-deep ${TEXT_WIDTH[format]}`} style={{ rotateX: textTilt, z: textZ, y: cardY }}>
        {line(0, <p className="mx-auto max-w-[9.5em] font-serif text-[clamp(1rem,2.2svh,1.5rem)] leading-snug">{wedding.familiesLine}</p>)}
        <h1 className="flex flex-col items-center font-script text-[clamp(2.500rem,min(12.500vw,8svh),5.500rem)] leading-[1.1]">
          {line(2, <>{wedding.partnerOne.first}<span className="label-caps mt-1 block tracking-[0.3em]">{wedding.partnerOne.last}</span></>)}
          {line(3, <span className="block py-[0.8svh] font-serif text-[clamp(1rem,2.4svh,1.5rem)]">&amp;</span>)}
          {line(4, <>{wedding.partnerTwo.first}<span className="label-caps mt-1 block tracking-[0.3em]">{wedding.partnerTwo.last}</span></>)}
        </h1>
        {line(6, <p className="font-serif text-[clamp(1.063rem,2.4svh,1.625rem)] tracking-wide">{wedding.displayDate}</p>)}
        {line(7, (
          <>
            <p className="font-serif text-[clamp(1.188rem,2.8svh,1.875rem)]">{wedding.venue.name}</p>
            <p className="label-caps mt-1 text-plum">{wedding.venue.city}</p>
          </>
        ))}
      </motion.div>
    </section>
  )
}
