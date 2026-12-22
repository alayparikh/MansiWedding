import type { ThreeElements } from '@react-three/fiber'
import { useEffect, useMemo } from 'react'
import { BufferAttribute, BufferGeometry, CanvasTexture, SRGBColorSpace } from 'three'
import { sealColorMap, sealNormalMap, type SealRelief } from '@/lib/seal'

/** Radius 1, facing +z. */
export function WaxSeal({ relief, ...group }: ThreeElements['group'] & { relief: SealRelief }) {
  const geometry = useMemo(() => {
    const rings = 64, segments = 128
    const position: number[] = [], uv: number[] = [], index: number[] = []
    for (let r = 0; r <= rings; r++) for (let s = 0; s <= segments; s++) {
      const a = (s / segments) * Math.PI * 2
      // Image space has y down, world space has y up.
      const radius = (r / rings) * relief.edge(-a)
      const x = Math.cos(a) * radius, y = Math.sin(a) * radius
      const px = Math.round((x * 0.5 + 0.5) * (relief.size - 1)), py = Math.round((0.5 - y * 0.5) * (relief.size - 1))
      position.push(x, y, r === rings ? 0 : relief.wax[py * relief.size + px] * 0.2)
      uv.push(x * 0.5 + 0.5, y * 0.5 + 0.5)
      if (r < rings && s < segments) {
        const k = r * (segments + 1) + s
        index.push(k, k + segments + 1, k + 1, k + 1, k + segments + 1, k + segments + 2)
      }
    }
    const g = new BufferGeometry()
    g.setAttribute('position', new BufferAttribute(new Float32Array(position), 3))
    g.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2))
    g.setIndex(index)
    g.computeVertexNormals()
    return g
  }, [relief])
  const normalMap = useMemo(() => new CanvasTexture(sealNormalMap(relief)), [relief])

  const colorMap = useMemo(() => {
    const texture = new CanvasTexture(sealColorMap(relief))
    texture.colorSpace = SRGBColorSpace
    texture.anisotropy = 8
    return texture
  }, [relief])

  useEffect(() => () => {
    geometry.dispose()
    normalMap.dispose()
    colorMap.dispose()
  }, [geometry, normalMap, colorMap])

  return (
    <group {...group}>
      <mesh geometry={geometry} castShadow>
        <meshPhysicalMaterial map={colorMap} metalness={0.8} roughness={0.27} normalMap={normalMap} clearcoat={0.4} clearcoatRoughness={0.2} envMapIntensity={2.1} />
      </mesh>
    </group>
  )
}
