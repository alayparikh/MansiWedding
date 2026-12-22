import { useTexture } from '@react-three/drei'
import { useEffect, useMemo } from 'react'
import { DoubleSide, MeshBasicMaterial, SRGBColorSpace, type Texture } from 'three'
import { art, FORMAT_WIDTH, type Format } from '@/lib/art'

const PAPER = ['flap', 'sides', 'pocket'] as const

/** The pictures already contain light and shadow, so they are shown as they are. */
function unlit(source: Texture, { transparent = false, vertexColors = true } = {}) {
  const map = source.clone()
  map.colorSpace = SRGBColorSpace
  map.anisotropy = 8
  return new MeshBasicMaterial({ map, transparent, vertexColors, side: DoubleSide, toneMapped: false, depthWrite: !transparent })
}

/** Final colour balance: warmer paper, brighter satin. */
function tint(material: MeshBasicMaterial, r: number, g: number, b: number) {
  material.color.setRGB(r, g, b)
  return material
}
const paper = (m: MeshBasicMaterial) => tint(m, 1.17, 1.13, 1.05)

export function useIntroMaterials(format: Format) {
  const textures = useTexture([...PAPER.map((n) => art(`${n}-${format}`)), art(`satin-${format}`), art(`band-${format === 'wide' ? 'wide' : 'phone'}`)])
  const materials = useMemo(() => {
    const [flap, sides, pocket, satin, band] = textures
    return { flap: paper(unlit(flap)), sides: paper(unlit(sides, { vertexColors: false })), pocket: paper(unlit(pocket, { vertexColors: false })), cloth: tint(unlit(satin), 1.2, 1.12, 1.13), band: unlit(band, { transparent: true }) }
  }, [textures])
  useEffect(() => () => Object.values(materials).forEach((m) => { m.map?.dispose(); m.dispose() }), [materials])
  return materials
}
export type IntroMaterials = ReturnType<typeof useIntroMaterials>

/** Texture coordinates for a point on the envelope, whose pictures cover a slightly larger area than the screen. */
export const paperUv = (x: number, y: number, width: number, format: Format): [number, number] => {
  const art = FORMAT_WIDTH[format]
  return [((x / width) * art) / (art + 1.4) + 0.5, y / 12 + 0.5]
}
