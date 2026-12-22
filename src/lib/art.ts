/**
 * Pictures rendered by scripts/render. Card, satin and envelope come in three
 * compositions; the one closest to the screen's shape is stretched to fit, so the
 * satin in the 3D opening lies exactly over the card in the page behind it.
 */
export type Format = 'phone' | 'tablet' | 'wide'

/** Width of each composition in world units; every one is 10 units tall. */
export const FORMAT_WIDTH: Record<Format, number> = { phone: 5.2, tablet: 7.6, wide: 16.6 }

export const formatFor = (aspect: number): Format => (aspect < 0.62 ? 'phone' : aspect < 1.1 ? 'tablet' : 'wide')

export const art = (name: string) => `/art/${name}.webp`

/** The bow being pulled open from below, one picture per step. Matches the constants in scripts/render/bow.py. */
export const BOW = { start: 4.7, end: 7.5, count: 64, width: 4.8, height: 7, centerY: -1.95 }
export const bowFrame = (i: number) => art(`bow/${String(i).padStart(2, '0')}`)
