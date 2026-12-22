import { motion, useReducedMotion, useScroll, useTransform } from 'motion/react'
import { useRef } from 'react'
import { PearlBorder } from '@/components/PearlBorder'
import { PhotoPlaceholder } from '@/components/PhotoPlaceholder'
import { ScratchCard } from '@/components/ScratchCard'
import { wedding } from '@/config/wedding'
import { art } from '@/lib/art'
import { useScrollTilt } from '@/hooks/use-scroll-tilt'

export function ScratchReveal() {
  const section = useRef<HTMLElement>(null)
  const reduce = useReducedMotion() ?? false
  const { scrollYProgress } = useScroll({ target: section, offset: ['start end', 'end start'] })
  const drift = useTransform(scrollYProgress, [0, 1], reduce ? ['0%', '0%'] : ['-9%', '9%'])
  const [cardRef, cardStyle] = useScrollTilt<HTMLDivElement>({ tilt: 30, depth: -220 })

  return (
    <section ref={section} aria-label="A photo of us" className="scene-3d relative grid min-h-[min(92svh,760px)] place-items-center overflow-hidden px-4 py-20">
      <motion.img src={art('nacre')} alt="" className="absolute inset-x-0 -top-[12%] h-[124%] w-full object-cover" style={{ y: drift }} />
      <PearlBorder className="absolute inset-7 sm:inset-10" />
      <motion.div ref={cardRef} style={cardStyle} className="relative">
        <ScratchCard>
          {wedding.photo ? <img src={wedding.photo.src} alt={wedding.photo.alt} style={{ scale: wedding.photo.zoom, transformOrigin: wedding.photo.focus }} className="size-full object-cover contrast-[1.04] saturate-[0.9] sepia-[0.28]" /> : <PhotoPlaceholder />}
        </ScratchCard>
      </motion.div>
    </section>
  )
}
