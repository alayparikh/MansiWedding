import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { CanvasTexture, DoubleSide, ExtrudeGeometry, Shape as Outline, SRGBColorSpace, type Group, type MeshBasicMaterial, type Vector3 } from 'three'
import type { SealRelief } from '@/lib/seal'
import { clamp01 } from '@/lib/utils'
import type { Format } from '@/lib/art'
import { paperUv, type IntroMaterials } from './materials'
import { Sheet, type Shape } from './Sheet'
import { ramp, useClock } from './timeline'
import { WaxSeal } from './WaxSeal'

const TOP = 5.6
const FLAP_LENGTH = 5.1
/** Fraction of the flap that runs straight down the sides before tapering to the tip. */
const SHOULDER = 0.5
const Z = 1.3
/** Shadows are laid over the pictures, tinted to match them. */
const SHADOW = { color: '#8a5a6c', opacity: 0.42, transparent: true }

const hingeAngle = (t: number) => ramp.flap(t) * 1.6
const curl = (t: number) => Math.sin(ramp.flap(t) * Math.PI) * 0.5

/** Point on the flap `s` of the way from hinge to tip, for a gently bending sheet. */
function flapPoint(s: number, t: number) {
  const a = hingeAngle(t) - curl(t) * 0.5, c = curl(t)
  const steps = 8
  let y = TOP, z = Z + 0.16
  for (let i = 0; i < steps; i++) {
    const phi = a + c * s * ((i + 0.5) / steps)
    y -= (Math.cos(phi) * s * FLAP_LENGTH) / steps
    z += (Math.sin(phi) * s * FLAP_LENGTH) / steps
  }
  return { y, z, angle: a + c * s }
}

function panel(points: [number, number][], uvAt: (x: number, y: number) => [number, number]) {
  const outline = new Outline()
  points.forEach(([x, y], i) => (i ? outline.lineTo(x, y) : outline.moveTo(x, y)))
  outline.closePath()
  const g = new ExtrudeGeometry(outline, { depth: 0.02, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 3 })
  const position = g.getAttribute('position'), uv = g.getAttribute('uv')
  for (let i = 0; i < position.count; i++) uv.setXY(i, ...uvAt(position.getX(i), position.getY(i)))
  return g
}

function insideShadow() {
  const canvas = document.createElement('canvas')
  canvas.width = 4
  canvas.height = 256
  const ctx = canvas.getContext('2d')!
  const g = ctx.createLinearGradient(0, 0, 0, 256)
  g.addColorStop(0, 'rgba(120,80,70,.8)')
  g.addColorStop(0.3, 'rgba(150,108,98,.45)')
  g.addColorStop(0.62, 'rgba(180,136,128,.14)')
  g.addColorStop(1, 'rgba(190,150,140,0)')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 4, 256)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  return texture
}

interface Props { width: number; format: Format; relief: SealRelief; materials: IntroMaterials }

export function Envelope({ width, format, relief, materials }: Props) {
  const clock = useClock()
  const body = useRef<Group>(null)
  const seal = useRef<Group>(null)
  const shade = useRef<MeshBasicMaterial>(null)
  const half = width / 2 + 0.6

  const uvAt = useMemo(() => (x: number, y: number) => paperUv(x, y, width, format), [width, format])
  const mapping = useMemo(() => (_u: number, _v: number, p: Vector3) => uvAt(p.x, p.y), [uvAt])
  const sides = useMemo(() => panel([[-half, 3.6], [0, 0.8], [half, 3.6], [half, -6], [-half, -6]], uvAt), [half, uvAt])
  const pocket = useMemo(() => panel([[-half, -3.7], [-0.25, -0.42], [0, -0.3], [0.25, -0.42], [half, -3.7], [half, -6], [-half, -6]], uvAt), [half, uvAt])
  const shadow = useMemo(() => insideShadow(), [])
  useEffect(() => () => { sides.dispose(); pocket.dispose() }, [sides, pocket])
  useEffect(() => () => shadow.dispose(), [shadow])

  const flap = useMemo<Shape>(() => (u, v, t, out: Vector3) => {
    const taper = clamp01((v - SHOULDER) / (1 - SHOULDER))
    // Rounded tip instead of a needle point.
    const w = half * (1 - taper) + 0.32 * Math.sqrt(clamp01(taper * (1 - taper)))
    const p = flapPoint(v, t)
    out.set((u * 2 - 1) * w, p.y, p.z)
  }, [half])

  // Cream paper edge that catches the light along the V.
  const rims = useMemo(() => [-1, 1].map((side): Shape => (u, v, t, out) => {
    flap(side < 0 ? 0 : 1, SHOULDER + v * (1 - SHOULDER), t, out)
    out.x -= side * u * 0.05
    out.z += 0.012
  }), [flap])

  useFrame(() => {
    const t = clock.current
    if (body.current) {
      body.current.position.y = -ramp.drop(t) * 12.5
      body.current.visible = ramp.drop(t) < 1
    }
    if (seal.current) {
      const p = flapPoint(0.955, t)
      seal.current.position.set(0, p.y, p.z)
      seal.current.rotation.x = -p.angle
      seal.current.visible = ramp.flap(t) < 1
    }
    if (shade.current) shade.current.opacity = ramp.inside(t)
  })

  return (
    <>
      <mesh position={[0, 1, Z - 0.15]}>
        <planeGeometry args={[half * 2 + 2, 10]} />
        <meshBasicMaterial ref={shade} map={shadow} transparent depthWrite={false} opacity={0} />
      </mesh>
      <group ref={body}>
        <mesh geometry={sides} material={materials.sides} position-z={Z} castShadow />
        <mesh geometry={sides} position-z={Z + 0.004} receiveShadow><shadowMaterial {...SHADOW} /></mesh>
        <mesh geometry={pocket} material={materials.pocket} position-z={Z + 0.07} castShadow />
        <mesh geometry={pocket} position-z={Z + 0.074} receiveShadow><shadowMaterial {...SHADOW} /></mesh>
      </group>
      <Sheet grid={[28, 44]} shape={flap} mapping={mapping} shade={0.55} material={materials.flap} shownWhen={(t) => ramp.flap(t) < 1} castShadow />
      {rims.map((shape, i) => (
        <Sheet key={i} grid={[1, 44]} shape={shape} shownWhen={(t) => ramp.flap(t) < 1}>
          <meshBasicMaterial color="#fff1ea" side={DoubleSide} toneMapped={false} />
        </Sheet>
      ))}
      <group ref={seal}>
        <WaxSeal relief={relief} position-z={0.02} scale={[0.86, 1, 1]} />
      </group>
    </>
  )
}
