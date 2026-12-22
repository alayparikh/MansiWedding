import { motion, useReducedMotion, useScroll, useSpring, useTransform } from 'motion/react'
import type { RefObject } from 'react'
import { useFormat } from '@/hooks/use-format'
import { art } from '@/lib/art'
import { springs } from '@/lib/motion-tokens'

/** Sculpted drapes pinned to the screen while `target` scrolls past, parting as it arrives. */
export function Curtains({ target }: { target: RefObject<HTMLElement | null> }) {
  const reduce = useReducedMotion() ?? false
  const size = useFormat() === 'phone' ? 'phone' : 'wide'
  const { scrollYProgress } = useScroll({ target, offset: ['start 85%', 'start start'] })
  const p = useSpring(scrollYProgress, springs.scroll)
  const range = (from: number, to: number) => [reduce ? to : from, to]
  const left = useTransform(p, [0, 1], range(34, 0).map((n) => `${n}%`))
  const right = useTransform(p, [0, 1], range(-34, 0).map((n) => `${n}%`))
  const turnLeft = useTransform(p, [0, 1], range(-38, 6))
  const turnRight = useTransform(p, [0, 1], range(38, -6))
  const drop = useTransform(p, [0, 1], range(-40, 0).map((n) => `${n}%`))
  const side = 'absolute top-0 h-full w-auto max-w-none drop-shadow-[0_6px_14px_rgb(120_70_110/0.28)]'

  return (
    <>
      <div aria-hidden className="pointer-events-none absolute inset-0">
        <div className="scene-3d sticky top-0 h-svh overflow-hidden">
          <motion.img src={art(`curtain-${size}`)} alt="" className={`${side} -left-[7vw] origin-left sm:left-0`} style={{ x: left, rotateY: turnLeft }} />
          <motion.div className="absolute inset-y-0 -right-[7vw] origin-right sm:right-0" style={{ x: right, rotateY: turnRight }}>
            <img src={art(`curtain-${size}`)} alt="" className="h-full w-auto max-w-none -scale-x-100 drop-shadow-[0_6px_14px_rgb(120_70_110/0.28)]" />
          </motion.div>
        </div>
      </div>
      {/* In front of the text, so events scroll away behind the valance. */}
      <div aria-hidden className="pointer-events-none absolute inset-0 z-10">
        <div className="sticky top-0 h-svh overflow-hidden">
          <motion.img
            src={art(`valance-${size}`)}
            alt=""
            className="absolute -top-1 left-1/2 w-[104%] max-w-none -translate-x-1/2 drop-shadow-[0_8px_12px_rgb(120_70_110/0.3)]"
            style={{ y: drop }}
          />
        </div>
      </div>
    </>
  )
}
