import { Volume2, VolumeX } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'

/** Music starts with the tap that opens the envelope; browsers block it any earlier. */
export function SoundToggle({ src, started }: { src: string; started: boolean }) {
  const audio = useRef<HTMLAudioElement>(null)
  const [playing, setPlaying] = useState(false)

  useEffect(() => {
    // Refused autoplay is fine: the button still shows "off" and works.
    if (started) audio.current?.play().catch(() => undefined)
  }, [started])

  const toggle = () => {
    const el = audio.current
    if (!el) return
    if (el.paused) el.play().catch(() => undefined)
    else el.pause()
  }
  const Icon = playing ? Volume2 : VolumeX
  return (
    <>
      <audio ref={audio} src={src} loop preload="none" onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} />
      <button
        type="button"
        onClick={toggle}
        aria-pressed={playing}
        aria-label="Background music"
        className="fixed right-5 bottom-5 z-40 grid size-12 cursor-pointer place-items-center rounded-full border border-white bg-white/70 text-plum shadow-[0_4px_16px_rgb(120_90_130/0.25)] backdrop-blur-sm"
      >
        <Icon className="size-4.5" strokeWidth={1.4} aria-hidden />
      </button>
    </>
  )
}
