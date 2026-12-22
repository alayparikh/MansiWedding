import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { Component, lazy, Suspense, useEffect, useState, type ReactNode } from 'react'
import { Button } from '@/components/ui/button'
import { SealImage } from '@/components/SealImage'
import { wedding } from '@/config/wedding'
import { useFormat } from '@/hooks/use-format'
import { art } from '@/lib/art'
import { motionTokens } from '@/lib/motion-tokens'

const IntroScene = lazy(() => import('@/three/IntroScene'))

function supportsWebGL() {
  try {
    const context = document.createElement('canvas').getContext('webgl2')
    context?.getExtension('WEBGL_lose_context')?.loseContext()
    return Boolean(context)
  } catch {
    return false
  }
}

/** If the 3D scene fails for any reason, guests still get the invitation. */
class SceneBoundary extends Component<{ onError: () => void; children: ReactNode }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  componentDidCatch(error: unknown) {
    console.error('3D opening failed; showing the simple version.', error)
    this.props.onError()
  }
  render() { return this.state.failed ? null : this.props.children }
}

interface Props { onOpen: () => void; onRevealText: () => void; onDone: () => void; done: boolean }

export function Intro({ onOpen, onRevealText, onDone, done }: Props) {
  const reduce = useReducedMotion() ?? false
  const format = useFormat()
  const [webgl] = useState(supportsWebGL)
  const [failed, setFailed] = useState(false)
  const [ready, setReady] = useState(false)
  const [playing, setPlaying] = useState(false)
  const simple = reduce || !webgl || failed
  const waiting = !playing && (ready || simple)

  useEffect(() => {
    if (failed && playing) onDone()
  }, [failed, playing, onDone])

  const open = () => {
    setPlaying(true)
    onOpen()
    if (simple) onDone()
  }

  return (
    <AnimatePresence>
      {!done && (
        <motion.div
          key="intro"
          className="fixed inset-0 z-50 h-svh overflow-hidden"
          exit={{ opacity: 0 }}
          transition={{ duration: motionTokens.duration.slow }}
        >
          <AnimatePresence>
            {(simple || !ready) && (
              <motion.div
                key="cover"
                className="absolute inset-0 bg-page"
                exit={{ opacity: 0 }}
                transition={{ duration: motionTokens.duration.slow }}
              >
                {/* A still of the closed envelope, with the seal where the 3D one will be. */}
                <img src={art(`cover-${format}`)} alt="" className="absolute inset-0 size-full object-fill" />
                <SealImage monogram={wedding.monogram} className="absolute top-[42.1%] left-1/2 h-[21.7svh] w-[18.7svh] max-w-none -translate-1/2 drop-shadow-[0_1svh_1.2svh_rgb(120_70_90/0.35)]" />
              </motion.div>
            )}
          </AnimatePresence>

          {!simple && (
            <SceneBoundary onError={() => setFailed(true)}>
              <Suspense fallback={null}>
                <div className="absolute inset-0">
                  <IntroScene
                    monogram={wedding.monogram}
                    playing={playing}
                    onReady={() => setReady(true)}
                    onRevealText={onRevealText}
                    onDone={onDone}
                  />
                </div>
              </Suspense>
            </SceneBoundary>
          )}

          <AnimatePresence>
            {waiting && (
              <motion.button
                key="open"
                type="button"
                onClick={open}
                className="absolute inset-0 cursor-pointer -outline-offset-8"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: motionTokens.duration.slow }}
              >
                <span className="absolute inset-x-0 bottom-[17svh] mx-auto w-fit rounded-full bg-white/70 px-6 py-2.5 font-serif text-xl text-plum-deep">
                  Tap to open
                </span>
              </motion.button>
            )}
          </AnimatePresence>

          <Button variant="pill" onClick={onDone} className="absolute left-4 bottom-[max(1rem,env(safe-area-inset-bottom))]">
            Skip
          </Button>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
