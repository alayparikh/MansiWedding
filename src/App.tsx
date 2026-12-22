import Lenis from 'lenis'
import { MotionConfig, useReducedMotion } from 'motion/react'
import { useCallback, useEffect, useState } from 'react'
import { SoundToggle } from '@/components/SoundToggle'
import { wedding } from '@/config/wedding'
import { Countdown } from '@/sections/Countdown'
import { DressCode } from '@/sections/DressCode'
import { Hero } from '@/sections/Hero'
import { Intro } from '@/sections/Intro'
import { Location } from '@/sections/Location'
import { ScratchReveal } from '@/sections/ScratchReveal'
import { TheDay } from '@/sections/TheDay'

export function App() {
  const reduce = useReducedMotion() ?? false
  const [opened, setOpened] = useState(false)
  const [revealed, setRevealed] = useState(false)
  const [done, setDone] = useState(false)

  const open = useCallback(() => setOpened(true), [])
  const reveal = useCallback(() => setRevealed(true), [])
  const finish = useCallback(() => {
    setOpened(true)
    setRevealed(true)
    setDone(true)
  }, [])

  useEffect(() => {
    document.documentElement.toggleAttribute('data-locked', !done)
    if (!done) window.scrollTo(0, 0)
    if (!done || reduce) return
    const lenis = new Lenis({ autoRaf: true, lerp: 0.11 })
    return () => lenis.destroy()
  }, [done, reduce])

  return (
    <MotionConfig reducedMotion="user">
      <main inert={!revealed}>
        <Hero revealed={revealed} />
        <Countdown />
        <ScratchReveal />
        <Location />
        <TheDay />
        <DressCode />
      </main>
      <Intro onOpen={open} onRevealText={reveal} onDone={finish} done={done} />
      {wedding.audio && <SoundToggle src={wedding.audio} started={opened} />}
    </MotionConfig>
  )
}
