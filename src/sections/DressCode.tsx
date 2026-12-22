import { motion, useReducedMotion } from 'motion/react'
import { OrnateFrame } from '@/components/OrnateFrame'
import { Reveal } from '@/components/Reveal'
import { SealImage } from '@/components/SealImage'
import { wedding } from '@/config/wedding'
import { art } from '@/lib/art'
import { useScrollTilt } from '@/hooks/use-scroll-tilt'
import { motionTokens, springs } from '@/lib/motion-tokens'

export function DressCode() {
  const [cardRef, cardStyle] = useScrollTilt<HTMLDivElement>({ tilt: 34 })
  const reduce = useReducedMotion() ?? false
  return (
    <section className="scene-3d relative grid min-h-svh place-items-center overflow-hidden bg-linear-to-b from-page to-[#f1ecff] px-6 py-24">
      <motion.div ref={cardRef} style={cardStyle} className="relative flex w-full max-w-sm flex-col items-center px-12 pt-20 pb-28 text-center">
        <OrnateFrame draw />
        <Reveal><h2 className="font-serif text-5xl leading-[0.95] text-plum-deep">Dress<br />Code</h2></Reveal>
        <Reveal delay={0.1} className="mt-3"><p className="font-script text-3xl text-plum-deep">{wedding.dressCode.style}</p></Reveal>
        <Reveal delay={0.2} className="-mx-6 mt-5"><img src={art('attire')} alt="" loading="lazy" className="aspect-[1000/860] w-full" /></Reveal>
        <Reveal delay={0.3} className="mt-8"><p className="text-[0.938rem] leading-relaxed">{wedding.dressCode.text}</p></Reveal>
        <motion.div
          className="absolute right-0 bottom-9 w-24"
          initial={{ opacity: 0, scale: reduce ? 1 : 1.9, rotate: reduce ? 0 : -24 }}
          whileInView={{ opacity: 1, scale: 1, rotate: 0 }}
          viewport={{ once: true, amount: 0.4 }}
          transition={{ ...springs.gentle, opacity: { duration: motionTokens.duration.fast } }}
        >
          <SealImage monogram={wedding.monogram} className="w-full drop-shadow-[0_6px_10px_rgb(120_80_90/0.35)]" />
        </motion.div>
      </motion.div>
    </section>
  )
}
