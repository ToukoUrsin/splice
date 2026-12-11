import React from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource/bebas-neue/400.css'
import '@fontsource/courier-prime/400.css'
import '@fontsource/courier-prime/700.css'
import '@fontsource/libre-franklin/400.css'
import '@fontsource/libre-franklin/600.css'
import './styles.css'
import App from './App'
import { Kitchen, Booth, Door } from './ui/Art'
// ?art=kitchen|day|booth|door|doorclosed shows one illustration alone (for screenshots)
const art = new URLSearchParams(location.search).get('art')
const ART: Record<string, React.ReactNode> = { kitchen: <Kitchen recorder who={['frank', 'dorothy', 'eddie', 'walt']} />, day: <Kitchen day who={['dorothy', 'eddie']} />, booth: <Booth />, door: <Door open />, doorclosed: <Door open={false} /> }
createRoot(document.getElementById('root')!).render(art && ART[art] ? <div className="stage">{ART[art]}</div> : <App />)
