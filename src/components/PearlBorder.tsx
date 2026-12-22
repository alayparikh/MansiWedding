import { useMemo } from 'react'
import { useSize } from '@/hooks/use-size'
import { art } from '@/lib/art'

type Bead = { x: number; y: number; r: number; kind: 'pearl' | 'crystal' | 'flower' }

/** One repeat of the string: a flower, then pearls graded around a crystal. */
const PATTERN: [Bead['kind'], number][] = [
  ['flower', 9], ['pearl', 3], ['pearl', 4], ['pearl', 3], ['crystal', 6.5], ['pearl', 3], ['pearl', 4], ['pearl', 3],
]
const REPEAT = PATTERN.reduce((sum, [, r]) => sum + r * 2 + 1, 0)

/** Pearls, crystals and tiny flowers strung around the parent. */
export function PearlBorder({ className }: { className?: string }) {
  const [ref, { width, height }] = useSize<HTMLDivElement>()
  const beads = useMemo(() => {
    if (!width || !height) return []
    const list: Bead[] = []
    const side = (length: number, place: (d: number) => [number, number]) => {
      const repeats = Math.max(1, Math.round(length / REPEAT))
      const stretch = length / (repeats * REPEAT)
      let d = -PATTERN[0][1] * stretch
      for (let i = 0; i < repeats * PATTERN.length; i++) {
        const [kind, r] = PATTERN[i % PATTERN.length]
        const [x, y] = place(d + r * stretch)
        list.push({ x, y, r, kind })
        d += (r * 2 + 1) * stretch
      }
    }
    side(width, (d) => [d, 0])
    side(height, (d) => [width, d])
    side(width, (d) => [width - d, height])
    side(height, (d) => [0, height - d])
    return list
  }, [width, height])

  return (
    <div ref={ref} aria-hidden className={className}>
      <svg width={width} height={height} className="overflow-visible">
        {beads.map((b, i) => <ellipse key={`s${i}`} cx={b.x + 1} cy={b.y + 2} rx={b.r} ry={b.r} fill="#8f6d92" opacity=".22" />)}
        {beads.map((b, i) => <image key={i} href={art(`bead-${b.kind}`)} x={b.x - b.r * 1.09} y={b.y - b.r * 1.09} width={b.r * 2.18} height={b.r * 2.18} />)}
      </svg>
    </div>
  )
}
