import { motion } from 'motion/react'
import { useMemo } from 'react'
import { useSize } from '@/hooks/use-size'
import { motionTokens } from '@/lib/motion-tokens'
import { cn } from '@/lib/utils'

type Point = [number, number]
/** [control, end] is a curve; [end] is a straight line. */
type Segment = [Point, Point] | [Point]

/** Outline from the top centre to the middle of the right side. Units: half the width. */
function quarter(k: number, halfHeight: number): { start: Point; segments: Segment[] } {
  const at = (x: number, y: number): Point => [x * k, y * k]
  const side: Point = [k, halfHeight]
  return {
    start: at(0, 0),
    segments: [
      [at(0.42, 0), at(0.6, 0.24)],
      [at(0.74, 0.24)],
      [at(0.86, 0.24)],
      [at(0.86, 0.39), at(1, 0.39)],
      [side],
    ],
  }
}

function outline(width: number, height: number, inset: number) {
  const w = width - inset * 2, h = height - inset * 2
  const { start, segments } = quarter(w / 2, h / 2)
  const points: { c?: Point; p: Point }[] = segments.map((s) => (s.length === 2 ? { c: s[0], p: s[1] } : { p: s[0] }))
  const place = ([x, y]: Point, sx: number, sy: number) =>
    `${(width / 2 + sx * x).toFixed(1)} ${(height / 2 + sy * (y - h / 2)).toFixed(1)}`
  const forward = (sx: number, sy: number) =>
    points.map(({ c, p }) => (c ? `Q${place(c, sx, sy)} ${place(p, sx, sy)}` : `L${place(p, sx, sy)}`)).join('')
  const backward = (sx: number, sy: number) =>
    points.map((_, i) => {
      const j = points.length - 1 - i
      const target = j ? points[j - 1].p : start
      const c = points[j].c
      return c ? `Q${place(c, sx, sy)} ${place(target, sx, sy)}` : `L${place(target, sx, sy)}`
    }).join('')
  return `M${place(start, 1, 1)}${forward(1, 1)}${backward(1, -1)}${forward(-1, -1)}${backward(-1, 1)}Z`
}

interface Props {
  className?: string
  /** Draw the outline when it scrolls into view. */
  draw?: boolean
}

/** Decorative outline that is recomputed for its box, so corners never stretch. */
export function OrnateFrame({ className, draw = false }: Props) {
  const [ref, { width, height }] = useSize<HTMLDivElement>()
  const paths = useMemo(() => (width && height
    ? { outer: outline(width, height, 3), inner: outline(width, height, 12) }
    : null), [width, height])
  const drawing = draw && {
    initial: { pathLength: 0 },
    whileInView: { pathLength: 1 },
    viewport: { once: true, amount: 0.3 },
    transition: { duration: motionTokens.duration.story * 1.4, ease: motionTokens.easing.sharp },
  }

  return (
    <div ref={ref} aria-hidden className={cn('pointer-events-none absolute inset-0', className)}>
      {paths && (
        <svg width={width} height={height} fill="none" className="overflow-visible">
          <motion.path d={paths.outer} stroke="#8d84a8" strokeWidth="1.100" {...drawing} />
          <motion.path d={paths.inner} stroke="#8d84a8" strokeWidth=".7" {...drawing} />
        </svg>
      )}
    </div>
  )
}
