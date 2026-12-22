import { motion } from 'motion/react'
import { useEffect, useState } from 'react'
import { Reveal } from '@/components/Reveal'
import { wedding } from '@/config/wedding'
import { art } from '@/lib/art'
import { useScrollTilt } from '@/hooks/use-scroll-tilt'

const target = new Date(wedding.date).getTime()

function useSecondsLeft() {
  const read = () => Math.max(0, Math.floor((target - Date.now()) / 1000))
  const [left, setLeft] = useState(read)
  useEffect(() => {
    const id = setInterval(() => setLeft(read()), 1000)
    return () => clearInterval(id)
  }, [])
  return left
}

export function Countdown() {
  const left = useSecondsLeft()
  const [plaqueRef, plaqueStyle] = useScrollTilt<HTMLDivElement>({ tilt: 55 })
  const units: [string, number][] = [
    ['Days', Math.floor(left / 86400)],
    ['Hours', Math.floor(left / 3600) % 24],
    ['Minutes', Math.floor(left / 60) % 60],
    ['Seconds', left % 60],
  ]

  return (
    <section className="scene-3d relative overflow-hidden bg-periwinkle px-3 py-16 text-center text-white">
      <Reveal><h2 className="font-serif text-5xl font-medium">Countdown</h2></Reveal>
      <motion.div ref={plaqueRef} style={plaqueStyle} className="relative mx-auto mt-6 grid aspect-[8.4/3.5] w-full max-w-xl place-items-center">
        <img src={art('plaque')} alt="" className="absolute inset-0 size-full drop-shadow-[0_10px_14px_rgb(60_64_130/0.35)]" />
        {left > 0 ? (
          <div className="relative grid w-[72%] grid-cols-4" role="timer" aria-label="Time until the wedding">
            {units.map(([label, value]) => (
              <div key={label} className="flex flex-col-reverse">
                <p className="mt-1.5 text-[0.625rem] sm:text-xs tracking-[0.12em] text-plum uppercase">{label}</p>
                <p className="font-serif text-[clamp(1.875rem,8vw,3rem)] leading-none text-plum-deep tabular-nums">{String(value).padStart(2, '0')}</p>
              </div>
            ))}
          </div>
        ) : (
          <p className="relative font-script text-4xl text-plum-deep">Today&rsquo;s the day</p>
        )}
      </motion.div>
      <Reveal className="mt-6"><p className="font-script text-5xl">See you soon!</p></Reveal>
    </section>
  )
}
