import { motion, useReducedMotion, useScroll, useSpring } from 'motion/react'
import { useRef } from 'react'
import { Curtains } from '@/components/Curtains'
import { Reveal } from '@/components/Reveal'
import { wedding, type WeddingEvent } from '@/config/wedding'
import { useScrollTilt } from '@/hooks/use-scroll-tilt'
import { springs } from '@/lib/motion-tokens'

function EventBlock({ event }: { event: WeddingEvent }) {
  const [blockRef, blockStyle] = useScrollTilt<HTMLElement>({ tilt: 32, depth: -120 })
  const list = useRef<HTMLOListElement>(null)
  const reduce = useReducedMotion() ?? false
  const { scrollYProgress } = useScroll({ target: list, offset: ['start 78%', 'end 60%'] })
  const drawn = useSpring(scrollYProgress, springs.scroll)

  return (
    <motion.article ref={blockRef} style={blockStyle}>
      <header className="text-center">
        <h3 className="font-script text-5xl text-plum-deep">{event.name}</h3>
        <p className="mt-2 font-serif text-xl text-plum-deep">{event.date}</p>
        <p className="mt-1 text-sm">{event.venue}</p>
      </header>
      <ol ref={list} className="relative mx-auto mt-8 w-fit space-y-8 pl-7">
        <motion.span aria-hidden className="absolute top-2 bottom-2 left-1 w-px origin-top bg-[#a593b0]" style={{ scaleY: reduce ? 1 : drawn }} />
        {event.timeline.map((entry) => (
          <li key={entry.title} className="relative">
            <span aria-hidden className="absolute top-2.5 -left-[1.6875rem] size-2 rotate-45 border border-[#a593b0] bg-white" />
            <Reveal>
              <p className="font-serif text-2xl leading-none text-plum-deep">{entry.time}</p>
              <h4 className="label-caps mt-1.5 text-plum-deep">{entry.title}</h4>
              <p className="mt-0.5 max-w-44 text-sm">{entry.note}</p>
            </Reveal>
          </li>
        ))}
      </ol>
      {event.dress && <p className="mx-auto mt-8 max-w-48 text-center text-sm"><span className="label-caps block text-plum-deep">Dress</span>{event.dress}</p>}
    </motion.article>
  )
}

export function TheDay() {
  const section = useRef<HTMLElement>(null)
  const [first, second] = wedding.day.title
  return (
    <section ref={section} className="relative bg-linear-to-b from-page via-[#fdf0f8] to-page">
      <Curtains target={section} />
      <div className="scene-3d relative mx-auto flex w-[62vw] max-w-md flex-col gap-28 pt-[24svh] pb-[22svh]">
        <Reveal className="text-center">
          <h2 className="font-script text-7xl leading-[0.95] text-plum-deep">
            <span className="block pr-8">{first} </span>
            <span className="block pl-6">{second}</span>
          </h2>
          <p className="mx-auto mt-6 max-w-48">{wedding.day.intro}</p>
        </Reveal>
        {wedding.day.events.map((event) => <EventBlock key={event.name} event={event} />)}
      </div>
    </section>
  )
}
