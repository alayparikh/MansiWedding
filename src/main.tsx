import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource/pinyon-script/latin-400.css'
import '@fontsource/cormorant-garamond/latin-400.css'
import '@fontsource/cormorant-garamond/latin-500.css'
import '@fontsource/jost/latin-400.css'
import 'lenis/dist/lenis.css'
import './index.css'
import { App } from './App'

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
