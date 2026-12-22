import { motion } from 'motion/react'
import { Reveal } from '@/components/Reveal'
import { Button } from '@/components/ui/button'
import { wedding } from '@/config/wedding'
import { art } from '@/lib/art'
import { useScrollTilt } from '@/hooks/use-scroll-tilt'

export function Location() {
  const { name, city, paragraphs, mapUrl } = wedding.venue
  const [sketchRef, sketchStyle] = useScrollTilt<HTMLDivElement>({ tilt: 48 })
  return (
    <section className="scene-3d relative flex flex-col items-center overflow-hidden bg-linear-to-b from-[#fbf2fe] to-page px-6 pt-24 pb-28 text-center">
      <Reveal><h2 className="font-serif text-5xl text-plum-deep">Location</h2></Reveal>
      <Reveal delay={0.1} className="mt-3">
        <p className="font-script text-4xl text-plum-deep">{name}</p>
        <p className="label-caps mt-3">{city}</p>
      </Reveal>
      <Reveal delay={0.2} className="mt-8 max-w-[34rem] space-y-4 leading-relaxed">
        {paragraphs.map((p) => <p key={p}>{p}</p>)}
      </Reveal>
      <motion.div ref={sketchRef} style={sketchStyle} className="-mx-6 mt-6 w-[calc(100%+3rem)] max-w-2xl">
        <img src={art('venue')} alt="" loading="lazy" className="aspect-[1400/760] w-full" />
      </motion.div>
      <Reveal className="mt-10">
        <Button asChild>
          <a href={mapUrl} target="_blank" rel="noreferrer">Get directions<span className="sr-only"> (opens a map in a new tab)</span></a>
        </Button>
      </Reveal>
    </section>
  )
}
