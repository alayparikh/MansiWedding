import { useFrame, type ThreeElements } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { BufferAttribute, BufferGeometry, Vector3, type Mesh } from 'three'
import { useClock } from './timeline'

export type Shape = (u: number, v: number, t: number, out: Vector3) => void

interface SheetProps extends Omit<ThreeElements['mesh'], 'visible'> {
  /** Grid resolution along u and v. */
  grid: [number, number]
  /** Surface position at (u, v), both 0 to 1, at time t. */
  shape: Shape
  shownWhen?: (t: number) => boolean
  /** Texture coordinate of a point, given its (u, v) and resting place. Defaults to world position. */
  mapping?: (u: number, v: number, rest: Vector3) => [number, number]
  /** How strongly folds brighten and darken the picture. Flat, facing the viewer, is always unchanged. */
  shade?: number
}

/** Direction to the light, top left, as in the rendered pictures. */
const LIGHT = new Vector3(-0.42, 0.5, 0.76).normalize()

/** A flexible surface (paper, satin, ribbon) recalculated only while the clock moves. */
export function Sheet({ grid: [nu, nv], shape, shownWhen, mapping, shade = 0, children, ...mesh }: SheetProps) {
  const clock = useClock()
  const ref = useRef<Mesh>(null)
  const drawnAt = useRef(-1)
  const point = useMemo(() => new Vector3(), [])

  const geometry = useMemo(() => {
    const g = new BufferGeometry()
    const count = (nu + 1) * (nv + 1)
    const uv = new Float32Array(count * 2)
    const index: number[] = []
    const p = new Vector3()
    for (let j = 0, k = 0; j <= nv; j++) for (let i = 0; i <= nu; i++, k++) {
      // Texture sticks to the resting shape, so it travels with the fabric.
      shape(i / nu, j / nv, 0, p)
      const [x, y] = mapping ? mapping(i / nu, j / nv, p) : [p.x / 10 + 0.5, p.y / 10 + 0.5]
      uv[k * 2] = x
      uv[k * 2 + 1] = y
      if (i < nu && j < nv) {
        const a = k, b = k + 1, c = k + nu + 1, d = c + 1
        index.push(a, b, d, a, d, c)
      }
    }
    g.setAttribute('position', new BufferAttribute(new Float32Array(count * 3), 3))
    g.setAttribute('uv', new BufferAttribute(uv, 2))
    if (shade) g.setAttribute('color', new BufferAttribute(new Float32Array(count * 3).fill(1), 3))
    g.setIndex(index)
    return g
  }, [nu, nv, shape, mapping, shade])

  useEffect(() => {
    drawnAt.current = -1
    return () => geometry.dispose()
  }, [geometry])

  useFrame(() => {
    const t = clock.current
    if (!ref.current || drawnAt.current === t) return
    drawnAt.current = t
    ref.current.visible = shownWhen ? shownWhen(t) : true
    if (!ref.current.visible) return
    const position = geometry.getAttribute('position') as BufferAttribute
    for (let j = 0, k = 0; j <= nv; j++) for (let i = 0; i <= nu; i++, k++) {
      shape(i / nu, j / nv, t, point)
      position.setXYZ(k, point.x, point.y, point.z)
    }
    position.needsUpdate = true
    geometry.computeVertexNormals()
    if (!shade) return
    const normal = geometry.getAttribute('normal'), color = geometry.getAttribute('color')
    for (let k = 0; k < normal.count; k++) {
      point.fromBufferAttribute(normal, k)
      if (point.z < 0) point.negate()
      const lit = Math.min(1.12, Math.max(0.55, 1 + shade * (point.dot(LIGHT) - LIGHT.z)))
      // Shadows stay warm rather than turning grey.
      color.setXYZ(k, lit, lit * 0.94 + 0.06 * Math.min(1, lit), lit * 0.97 + 0.03)
    }
    color.needsUpdate = true
  })

  return (
    <mesh ref={ref} geometry={geometry} frustumCulled={false} {...mesh}>
      {children}
    </mesh>
  )
}
