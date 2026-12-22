import { clamp01, smoothstep } from './utils'

/** Wax seal relief, generated in the browser so the monogram follows the config. */
export interface SealRelief {
  size: number
  height: Float32Array
  /** The wax alone, without the letters. */
  wax: Float32Array
  /** Where the letters are, 0 to 1. */
  ink: Float32Array
  /** Radius of the wax blob at angle `a`, where 1 is the edge of the image. */
  edge: (a: number) => number
}

const SIZE = 512

const edge = (a: number) =>
  0.89 + 0.03 * Math.sin(a * 2 + 1.1) + 0.028 * Math.sin(a * 3 + 0.4) + 0.014 * Math.sin(a * 5 + 2) + 0.007 * Math.sin(a * 9 + 1)

function blur(src: Float32Array, n: number, r: number) {
  const tmp = new Float32Array(src.length)
  const run = (from: Float32Array, to: Float32Array, step: number, line: number) => {
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      let sum = 0
      for (let k = -r; k <= r; k++) sum += from[j * line + Math.min(n - 1, Math.max(0, i + k)) * step]
      to[j * line + i * step] = sum / (2 * r + 1)
    }
  }
  run(src, tmp, 1, n)
  run(tmp, src, n, 1)
}

async function build(monogram: string): Promise<SealRelief> {
  const font = `${SIZE * 0.4}px "Pinyon Script"`
  await document.fonts.load(font, monogram).catch(() => undefined)

  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = SIZE
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  if (!ctx) throw new Error('2D canvas is unavailable')
  ctx.font = font
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.lineWidth = SIZE * 0.013
  // Script letters lean past their nominal width, so measure what is really drawn.
  const box = ctx.measureText(monogram)
  const inkWidth = box.actualBoundingBoxLeft + box.actualBoundingBoxRight
  const fit = Math.min(1, (SIZE * 0.41) / inkWidth)
  ctx.translate(SIZE / 2, SIZE * 0.51)
  ctx.scale(fit, fit * 1.3)
  ctx.translate((box.actualBoundingBoxLeft - box.actualBoundingBoxRight) / 2, 0)
  ctx.fillText(monogram, 0, 0)
  ctx.strokeText(monogram, 0, 0)

  const data = ctx.getImageData(0, 0, SIZE, SIZE).data
  const text = new Float32Array(SIZE * SIZE)
  for (let i = 0; i < text.length; i++) text[i] = data[i * 4 + 3] / 255
  const ink = text.slice()
  blur(text, SIZE, 1)
  blur(text, SIZE, 1)

  const height = new Float32Array(SIZE * SIZE)
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    const nx = (x / SIZE) * 2 - 1, ny = (y / SIZE) * 2 - 1
    const r = Math.hypot(nx, ny), a = Math.atan2(ny, nx)
    const oval = Math.hypot(nx / 0.88, ny)
    const rim = Math.sqrt(clamp01(1 - (r / edge(a)) ** 6))
    // The stamp leaves a flat oval; wax squeezed out around it forms a thick, uneven lip.
    const pressed = 1 - 0.4 * smoothstep(0.735, 0.665, oval)
    const lip = (0.07 + 0.05 * Math.sin(a * 3 + 1) + 0.03 * Math.sin(a * 7)) * Math.exp(-(((r - 0.8) / 0.06) ** 2))
    const rings = 0.13 * Math.exp(-(((oval - 0.615) / 0.014) ** 2)) + 0.09 * Math.exp(-(((oval - 0.565) / 0.009) ** 2))
    height[y * SIZE + x] = rim * (pressed + lip) + rings
  }
  // Tiny air bubbles, always in the same places.
  let seed = 7
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  for (let i = 0; i < 26; i++) {
    const a = random() * Math.PI * 2, r = 0.2 + random() * 0.62, size = 1.5 + random() * 3
    const cx = Math.round((Math.cos(a) * r * 0.5 + 0.5) * SIZE), cy = Math.round((Math.sin(a) * r * 0.5 + 0.5) * SIZE)
    for (let y = -8; y <= 8; y++) for (let x = -8; x <= 8; x++) {
      height[(cy + y) * SIZE + cx + x] -= 0.018 * Math.exp(-(x * x + y * y) / (size * size))
    }
  }
  blur(height, SIZE, 1)
  const wax = height.slice()
  for (let i = 0; i < height.length; i++) height[i] += text[i] * 0.2
  return { size: SIZE, height, wax, ink, edge }
}

const cache = new Map<string, Promise<SealRelief>>()
export function getSealRelief(monogram: string) {
  let relief = cache.get(monogram)
  if (!relief) cache.set(monogram, (relief = build(monogram)))
  return relief
}

function paint(relief: SealRelief, strength: number, pixel: (n: [number, number, number], x: number, y: number) => number[]) {
  const { size, height } = relief
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = size
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('2D canvas is unavailable')
  const image = ctx.createImageData(size, size)
  const at = (x: number, y: number) =>
    height[Math.min(size - 1, Math.max(0, y)) * size + Math.min(size - 1, Math.max(0, x))]
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const dx = (at(x + 1, y) - at(x - 1, y)) * strength
    const dy = (at(x, y + 1) - at(x, y - 1)) * strength
    const l = 1 / Math.hypot(dx, dy, 1)
    image.data.set(pixel([-dx * l, -dy * l, l], x, y), (y * size + x) * 4)
  }
  ctx.putImageData(image, 0, 0)
  return canvas
}

export const sealNormalMap = (relief: SealRelief) =>
  paint(relief, 11, (n) => [(n[0] * 0.5 + 0.5) * 255, (-n[1] * 0.5 + 0.5) * 255, (n[2] * 0.5 + 0.5) * 255, 255])

/** Deep maroon, so the letters stand out from the rose-gold wax. */
const INK = [104, 22, 44]
const WAX = [243, 205, 189]
const mix = (from: number[], to: number[], t: number) => from.map((c, i) => c + (to[i] - c) * t)

export const sealColorMap = (relief: SealRelief) =>
  paint(relief, 0, (_, x, y) => [...mix(WAX, INK, relief.ink[y * relief.size + x]), 255])

/** Flat, pre-lit picture of the seal for use in the page. */
export const sealPicture = (relief: SealRelief) =>
  paint(relief, 11, (n, x, y) => {
    const nx = (x / relief.size) * 2 - 1, ny = (y / relief.size) * 2 - 1
    // Reflect the view ray into a simple studio: bright window top left, soft strip on the right, dark floor.
    const rx = 2 * n[2] * n[0], ry = 2 * n[2] * n[1], rz = 2 * n[2] * n[2] - 1
    const window_ = clamp01(rx * -0.5 + ry * -0.66 + rz * 0.56)
    const strip = Math.exp(-(((rx - 0.62) / 0.16) ** 2)) * 0.3
    const shade = 0.5 + 0.42 * (0.5 - 0.5 * ry) + 0.3 * window_ ** 3 + strip * 0.5
    const spec = window_ ** 16 * 0.62
    const a = smoothstep(1, 0.97, Math.hypot(nx, ny) / relief.edge(Math.atan2(ny, nx)))
    const ink = relief.ink[y * relief.size + x]
    return mix([244, 206, 192], INK, ink).map((c) => Math.min(255, c * shade + 255 * spec * (1 - 0.7 * ink))).concat(a * 255)
  }).toDataURL()
