import { Environment, Lightformer } from '@react-three/drei'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { use, useCallback, useEffect, useRef } from 'react'
import type { DirectionalLight } from 'three'
import { formatFor } from '@/lib/art'
import { getSealRelief } from '@/lib/seal'
import { Envelope } from './Envelope'
import { useIntroMaterials } from './materials'
import { Ribbon } from './Ribbon'
import { SatinCloth } from './SatinCloth'
import { CAMERA_Z, ClockContext, FOV, INTRO_LENGTH, REVEAL_TEXT_AT, VIEW_HEIGHT } from './timeline'

export interface IntroSceneProps {
  monogram: string
  playing: boolean
  onReady: () => void
  onRevealText: () => void
  onDone: () => void
}

declare global {
  interface Window {
    /** Development only: freeze the opening at a moment, in seconds. */
    __introSeek?: number
  }
}

function World({ monogram, playing, onReady, onRevealText, onDone }: IntroSceneProps) {
  const clock = useRef(0)
  const frames = useRef(0)
  const fired = useRef({ text: false, done: false })
  const key = useRef<DirectionalLight>(null)
  const aspect = useThree((s) => s.size.width / s.size.height)
  const width = VIEW_HEIGHT * aspect
  const format = formatFor(aspect)
  const materials = useIntroMaterials(format)
  const bowLoaded = useRef(false)
  const onBow = useCallback(() => { bowLoaded.current = true; frames.current = 0 }, [])
  const relief = use(getSealRelief(monogram))

  useEffect(() => {
    const light = key.current
    if (!light) return
    const c = light.shadow.camera
    c.left = -width / 2 - 2
    c.right = width / 2 + 2
    c.top = 9
    c.bottom = -9
    c.far = 40
    c.updateProjectionMatrix()
  }, [width])

  useFrame((state, delta) => {
    // Two frames after the bow arrives, so it is already on screen when the cover fades.
    if (bowLoaded.current && frames.current++ === 2) onReady()
    const seek = import.meta.env.DEV ? window.__introSeek : undefined
    if (seek !== undefined) clock.current = seek
    // Clamped so a dropped frame slows the opening down instead of skipping part of it.
    else if (playing) clock.current = Math.min(INTRO_LENGTH, clock.current + Math.min(delta, 1 / 20))
    if (key.current) {
      const s = state.clock.elapsedTime
      key.current.position.x = -4 + Math.sin(s * 0.5) * 1.6 + state.pointer.x * 1.5
    }
    if (seek !== undefined) return
    if (clock.current >= REVEAL_TEXT_AT && !fired.current.text) {
      fired.current.text = true
      onRevealText()
    }
    if (clock.current >= INTRO_LENGTH && !fired.current.done) {
      fired.current.done = true
      onDone()
    }
  }, -1)

  return (
    <ClockContext value={clock}>
      <ambientLight intensity={0.85} color="#fff4fb" />
      <directionalLight ref={key} position={[-4, 9, 8]} intensity={1.95} color="#fff8f2" castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.0008} shadow-normalBias={0.03} shadow-radius={5} />
      <directionalLight position={[7, -3, 6]} intensity={0.25} color="#cfd4ff" />
      <Environment resolution={128} frames={1} environmentIntensity={0.55}>
        <color attach="background" args={['#cdbfd0']} />
        <Lightformer form="rect" intensity={2.2} color="#fff5ee" position={[-4, 6, 6]} scale={[9, 4, 1]} target={[0, 0, 0]} />
        <Lightformer form="rect" intensity={1.3} color="#dfe0ff" position={[7, 0, 5]} scale={[3, 9, 1]} target={[0, 0, 0]} />
        <Lightformer form="rect" intensity={1.2} color="#ffd9e2" position={[-7, -3, 5]} scale={[3, 7, 1]} target={[0, 0, 0]} />
      </Environment>
      <SatinCloth width={width} materials={materials} />
      <Ribbon width={width} materials={materials} onLoaded={onBow} />
      {/* Shadows of the parting satin fall on the page itself. */}
      <mesh position-z={-0.12} receiveShadow>
        <planeGeometry args={[width + 2, 12]} />
        <shadowMaterial color="#8a5a78" opacity={0.3} transparent />
      </mesh>
      <Envelope width={width} format={format} relief={relief} materials={materials} />
    </ClockContext>
  )
}

export default function IntroScene(props: IntroSceneProps) {
  return (
    <Canvas
      flat
      shadows="percentage"
      dpr={[1, 2]}
      camera={{ position: [0, 0, CAMERA_Z], fov: FOV, near: 1, far: 60 }}
      gl={{ alpha: true, antialias: true, powerPreference: 'high-performance' }}
      aria-hidden
    >
      <World {...props} />
    </Canvas>
  )
}
