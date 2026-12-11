// Cut-paper illustrations (original SVG). Figures are silhouettes: no faces, no likeness.
import React, { useEffect, useMemo, useState } from 'react'
const INK = '#121110', PAPER = '#ede4d0', AMBER = '#e6a03a', RED = '#c2361f'
function Snow({ n = 70, w = 1600, h = 900, seed = 3, clip }: { n?: number; w?: number; h?: number; seed?: number; clip?: string }) {
  const flakes = useMemo(() => { let s = seed; const r = () => (s = (s * 9301 + 49297) % 233280) / 233280; return Array.from({ length: n }, () => ({ x: r() * w, d: 6 + r() * 10, del: -r() * 12, sz: 1.5 + r() * 3.5, o: 0.4 + r() * 0.6 })) }, [n, w, seed])
  return <g clipPath={clip}>{flakes.map((f, i) => <circle key={i} className="flake" cx={f.x} cy={-10} r={f.sz} fill="#e9eef3" opacity={f.o} style={{ animationDuration: f.d + 's', animationDelay: f.del + 's', ['--fall' as any]: h + 40 + 'px' }} />)}</g>
}
export function Defs() {
  return <defs>
    <filter id="paper" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="5" dy="7" stdDeviation="0" floodColor="#000" floodOpacity="0.35" /></filter>
    <filter id="soft"><feGaussianBlur stdDeviation="30" /></filter>
    <linearGradient id="rimfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#e6a03a" stopOpacity="0.6" /><stop offset="0.38" stopColor="#e6a03a" stopOpacity="0.45" /><stop offset="0.62" stopColor="#e6a03a" stopOpacity="0" /></linearGradient>
    <radialGradient id="lamp" cx="50%" cy="0%" r="80%"><stop offset="0" stopColor="#f2c27a" stopOpacity="0.55" /><stop offset="0.5" stopColor="#c9893f" stopOpacity="0.18" /><stop offset="1" stopColor="#000" stopOpacity="0" /></radialGradient>
    <radialGradient id="dial" cx="50%" cy="50%" r="50%"><stop offset="0" stopColor="#ffe2a6" /><stop offset="0.6" stopColor={AMBER} /><stop offset="1" stopColor="#7a4a14" /></radialGradient>
    <linearGradient id="nightwin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0d1424" /><stop offset="1" stopColor="#25324a" /></linearGradient>
    <linearGradient id="daywin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#9aa7b2" /><stop offset="1" stopColor="#d9dfe2" /></linearGradient>
    <clipPath id="win"><rect x="150" y="150" width="330" height="390" /></clipPath>
    <clipPath id="doorclip"><rect x="0" y="0" width="1600" height="900" /></clipPath>
  </defs>
}

// one-piece silhouettes, local units: head centre at 0,0, head radius 40
const HEAD = 'M-16,36 C-30,30 -40,14 -40,-4 C-40,-28 -22,-44 0,-44 C22,-44 40,-28 40,-4 C40,14 30,30 16,36'
const BUST = HEAD + ' L18,52 C60,58 96,74 112,104 C124,128 128,170 130,220 L-130,220 C-128,170 -124,128 -112,104 C-96,74 -60,58 -18,52 Z'
const STAND = HEAD + ' L18,50 C44,54 64,62 72,80 C80,100 82,150 84,210 C86,250 86,280 82,300 L70,302 C66,270 64,240 62,200 L58,300 C58,320 56,340 52,360 L46,600 L10,600 L2,370 L-2,370 L-10,600 L-46,600 L-52,360 C-56,340 -58,320 -58,300 L-62,200 C-64,240 -66,270 -70,302 L-82,300 C-86,280 -86,250 -84,210 C-82,150 -80,100 -72,80 C-64,62 -44,54 -18,50 Z'
const WOMAN = HEAD + ' L16,50 C40,54 58,62 64,80 C70,100 72,130 72,150 L74,192 C60,200 52,210 48,232 C60,340 90,500 112,640 L-112,640 C-90,500 -60,340 -48,232 C-52,210 -60,200 -74,192 L-72,150 C-72,130 -70,100 -64,80 C-58,62 -40,54 -16,50 Z M38,-30 a17,17 0 1,0 0.1,0 Z'
const COAT = HEAD + ' L18,50 C50,56 74,66 84,90 C96,120 100,200 104,300 C108,400 116,520 124,640 L-124,640 C-116,520 -108,400 -104,300 C-100,200 -96,120 -84,90 C-74,66 -50,56 -18,50 Z'
const FEDORA = 'M-34,-30 C-36,-58 -22,-72 -6,-70 L0,-62 L6,-70 C22,-72 36,-58 34,-30 Z M-70,-26 C-44,-40 44,-40 70,-26 C44,-18 -44,-18 -70,-26 Z'
const CAP = 'M-42,-12 C-44,-40 -20,-52 4,-50 C28,-48 42,-36 44,-22 L74,-14 C80,-11 77,-5 69,-5 L-41,-5 Z'
const HEADPHONES = 'M-46,-6 C-48,-70 48,-70 46,-6 L39,-6 C40,-58 -40,-58 -39,-6 Z M-54,-22 a11,18 0 1,0 0.1,0 Z M54,-22 a11,18 0 1,0 0.1,0 Z'
function Fig({ d, x, y, s = 1, rim = 0, extra, fill = INK }: { d: string; x: number; y: number; s?: number; rim?: number; extra?: React.ReactNode; fill?: string }) {
  return <g transform={'translate(' + x + ',' + y + ') scale(' + s + ')'} filter="url(#paper)">
    {rim !== 0 && <path d={d} fill="url(#rimfade)" transform={'translate(' + rim * 0.5 + ',-1)'} />}
    <path d={d} fill={fill} />{extra}
  </g>
}
function usePortrait() {
  const q = '(max-aspect-ratio: 4/5)'
  const [p, setP] = useState(() => typeof matchMedia !== 'undefined' && matchMedia(q).matches)
  useEffect(() => { const m = matchMedia(q); const f = () => setP(m.matches); m.addEventListener('change', f); return () => m.removeEventListener('change', f) }, [])
  return p
}
export function Kitchen({ glow = 0, day = false, who = ['frank', 'dorothy', 'eddie'], recorder = false, top = false, talk }: { glow?: number; day?: boolean; who?: string[]; recorder?: boolean; top?: boolean; talk?: string }) {
  const tk = (n: string) => 'fig ' + n + (talk === n ? ' talk' : '')
  const wall = day ? '#b9ab90' : '#2b2620', floor = day ? '#8d7a5c' : '#1d1915'
  const portrait = usePortrait() // phones: keep the whole table in shot, wall and floor run on above and below
  return <svg className="art kitchen" viewBox={portrait ? '370 20 1010 880' : '0 0 1600 900'} preserveAspectRatio={portrait ? (top ? 'xMidYMin meet' : 'xMidYMid meet') : 'xMidYMid slice'} style={{ overflow: 'visible' }} aria-hidden>
    <Defs />
    <rect y="-1400" width="1600" height="2300" fill={wall} />
    <rect y="700" width="1600" height="1400" fill={floor} />
    {/* window */}
    <rect x="140" y="140" width="350" height="410" fill={day ? '#d8cdb5' : '#3a332a'} filter="url(#paper)" />
    <rect x="150" y="150" width="330" height="390" fill={day ? 'url(#daywin)' : 'url(#nightwin)'} />
    <Snow clip="url(#win)" n={day ? 30 : 55} h={560} seed={day ? 7 : 3} />
    <rect x="309" y="150" width="12" height="390" fill={day ? '#d8cdb5' : '#3a332a'} /><rect x="150" y="340" width="330" height="12" fill={day ? '#d8cdb5' : '#3a332a'} />
    {/* doorway */}
    <rect x="560" y="180" width="200" height="520" fill={day ? '#6e5f48' : '#3d3226'} filter="url(#paper)" />
    <rect x="575" y="195" width="170" height="505" fill={day ? '#e4d8bd' : '#7a5a35'} opacity={day ? 1 : 0.55} />
    {/* counter + stove */}
    <rect x="1040" y="520" width="520" height="190" fill={day ? '#7d6a4f' : '#3b3128'} filter="url(#paper)" />
    <rect x="1040" y="505" width="520" height="22" fill={day ? '#cfc3a8' : '#5b4f42'} />
    {/* radio */}
    <g filter="url(#paper)" transform="translate(1300,380)">
      <rect width="200" height="128" rx="34" fill="#6b3d22" />
      <rect x="18" y="22" width="96" height="84" rx="10" fill="#3a2214" />
      {Array.from({ length: 7 }, (_, i) => <rect key={i} x="26" y={32 + i * 11} width="80" height="4" fill="#5a341d" />)}
      <circle cx="152" cy="62" r="30" fill="#2a170c" />
      <circle cx="152" cy="62" r="26" fill="url(#dial)" opacity={0.25 + glow * 0.75} />
      <rect x="150" y="38" width="3" height="24" fill={INK} transform={'rotate(' + (20 + glow * 40) + ' 152 62)'} />
    </g>
    {!day && <circle cx="1452" cy="442" r={90 + glow * 40} fill={AMBER} opacity={0.06 + glow * 0.12} filter="url(#soft)" />}
    {/* lamp */}
    <rect x="799" y="0" width="3" height="150" fill={INK} />
    <path d="M740,190 L860,190 L830,150 L770,150 Z" fill={day ? '#5a4a35' : '#1b1712'} filter="url(#paper)" />
    {!day && <path d="M740,190 L860,190 L1180,900 L420,900 Z" fill="url(#lamp)" />}
    {/* figures behind the table */}
    {who.includes('eddie') && <g className={tk('eddie')}><Fig d={STAND} x={668} y={292} s={0.68} rim={day ? 0 : 5} /></g>}
    {who.includes('frank') && <g className={tk('frank')}><Fig d={BUST} x={496} y={432} s={0.98} rim={day ? 0 : 5} extra={<path d={CAP} fill={INK} />} /></g>}
    {who.includes('walt') && <Fig d={BUST} x={1080} y={440} s={0.92} rim={day ? 0 : -5} extra={<><path d={FEDORA} fill={INK} /><rect x="-34" y="-40" width="68" height="7" fill="#2a2420" /></>} />}
    {/* table */}
    <path d="M520,640 L1080,640 L1120,690 L480,690 Z" fill={day ? '#6b4f32' : '#4a3522'} filter="url(#paper)" />
    <rect x="520" y="690" width="22" height="160" fill={day ? '#5a4129' : '#35261a'} /><rect x="1058" y="690" width="22" height="160" fill={day ? '#5a4129' : '#35261a'} />
    {recorder && <g filter="url(#paper)" transform="translate(760,572)">
      <rect width="190" height="70" rx="6" fill="#2d2b28" /><circle cx="50" cy="32" r="24" fill="#47433d" /><circle cx="140" cy="32" r="24" fill="#47433d" />
      <circle cx="50" cy="32" r="6" fill={PAPER} /><circle cx="140" cy="32" r="6" fill={PAPER} /><rect x="20" y="58" width="150" height="6" fill="#1a1918" /></g>}
    {who.includes('frank') && <g filter="url(#paper)">
      <path d="M548,560 C580,596 612,612 676,616 C694,617 696,640 678,642 L586,644 C556,642 540,618 540,596 Z" fill={INK} />
      <rect x="682" y="606" width="26" height="34" rx="3" fill="#d9cdb2" /><path d="M708,614 C722,614 722,632 708,632" stroke="#d9cdb2" strokeWidth="5" fill="none" />
    </g>}
    {who.includes('walt') && <path d="M1010,566 C990,600 966,614 912,620 C896,621 894,640 912,642 L990,644 C1014,642 1028,620 1026,598 Z" fill={INK} filter="url(#paper)" />}
    {/* standing figures */}
    {who.includes('dorothy') && <g className={tk('dorothy')}><Fig d={WOMAN} x={1240} y={355} s={0.82} rim={day ? 0 : -5} extra={<path d="M-74,150 C-30,178 30,178 74,150 L74,192 C30,214 -30,214 -74,192 Z" fill="#2c2722" />} /></g>}
  </svg>
}
export function Booth({ lamp = false, onAir = true }: { lamp?: boolean; onAir?: boolean }) {
  const lit = onAir || lamp
  return <svg className="art" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden>
    <Defs />
    <defs>
      <linearGradient id="studio" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3b4552" /><stop offset="1" stopColor="#222a33" /></linearGradient>
      <radialGradient id="pool" cx="50%" cy="10%" r="70%"><stop offset="0" stopColor="#f4cf8e" stopOpacity="0.5" /><stop offset="0.55" stopColor="#c9893f" stopOpacity="0.12" /><stop offset="1" stopColor="#000" stopOpacity="0" /></radialGradient>
      <linearGradient id="chrome" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#5d6168" /><stop offset="0.45" stopColor="#c9ccd1" /><stop offset="1" stopColor="#4a4d53" /></linearGradient>
      <linearGradient id="desk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3a2c20" /><stop offset="1" stopColor="#1c150f" /></linearGradient>
      <clipPath id="glass"><rect x="250" y="150" width="1100" height="420" /></clipPath>
    </defs>
    <rect width="1600" height="900" fill="#1a1c21" />
    {Array.from({ length: 9 }, (_, i) => Array.from({ length: 3 }, (_, j) => <rect key={i + '-' + j} x={i * 180 + 4} y={j * 64 + 2} width="172" height="58" fill="#20232a" />))}
    {/* control-room glass */}
    <rect x="226" y="126" width="1148" height="468" fill="#2b2f36" filter="url(#paper)" />
    <rect x="250" y="150" width="1100" height="420" fill="url(#studio)" />
    <g clipPath="url(#glass)">
      <rect x="250" y="150" width="1100" height="420" fill="url(#pool)" />
      {[330, 1110].map(px => <g key={px}><rect x={px} y="196" width="160" height="300" rx="4" fill="#2c3540" /><rect x={px + 8} y="204" width="144" height="284" fill="#323c48" />
        {Array.from({ length: 13 }, (_, r) => Array.from({ length: 6 }, (_, c) => <circle key={r + '-' + c} cx={px + 22 + c * 23} cy={218 + r * 21} r="3.2" fill="#1f262e" />))}</g>)}
      <rect x="560" y="300" width="56" height="40" fill="#20262d" /><circle cx="588" cy="320" r="13" fill="#2c343d" /><circle cx="588" cy="320" r="5" fill="#161a1f" />
      <Fig d={BUST} x={830} y={330} s={1.15} rim={-5} extra={<path d={HEADPHONES} fill="#26282c" />} />
      <rect x="250" y="520" width="1100" height="50" fill="#1b1f25" /><rect x="250" y="516" width="1100" height="6" fill="#3a434e" />
      <g transform="rotate(-4 960 532)"><rect x="910" y="522" width="110" height="34" fill="#d9d0bd" opacity="0.8" />{[0, 1, 2, 3].map(k => <rect key={k} x="920" y={528 + k * 6} width={k === 3 ? 50 : 88} height="2" fill="#6b6457" />)}</g>
      <rect x="430" y="508" width="70" height="14" rx="3" fill="#2a2f36" /><circle cx="447" cy="515" r="3" fill="#e6a03a" opacity="0.8" />
      {/* ribbon mic on a stand */}
      <g filter="url(#paper)"><rect x="707" y="452" width="10" height="70" fill="#3d4046" />
        <rect x="680" y="350" width="64" height="112" rx="30" fill="url(#chrome)" />
        {Array.from({ length: 9 }, (_, i) => <rect key={i} x="688" y={364 + i * 10} width="48" height="3" fill="#3b3e44" opacity="0.7" />)}
        <rect x="676" y="400" width="72" height="10" rx="3" fill="#2d3035" /></g>
      <path d="M250,150 L520,150 L330,570 L250,570 Z" fill="#fff" opacity="0.04" /><path d="M560,150 L610,150 L420,570 L370,570 Z" fill="#fff" opacity="0.03" />
    </g>
    {/* on-air sign */}
    {lit && <ellipse cx="800" cy="82" rx="190" ry="60" fill="#ff3b1f" opacity="0.22" filter="url(#soft)" />}
    <rect x="690" y="56" width="220" height="52" rx="8" fill={lit ? '#b3261e' : '#3a1d18'} filter="url(#paper)" />
    <text x="800" y="94" textAnchor="middle" fontFamily="Bebas Neue" fontSize="36" letterSpacing="7" fill={lit ? '#ffe9dc' : '#7a5248'} style={lit ? { filter: 'drop-shadow(0 0 6px #ff6a4a)' } : undefined}>ON AIR</text>
    {/* console in front of the glass */}
    <rect x="0" y="594" width="1600" height="306" fill="#15171b" />
    <g transform="translate(0,56)">
    <path d="M0,640 L1600,640 L1600,900 L0,900 Z" fill="url(#desk)" />
    <path d="M0,622 L1600,622 L1600,648 L0,648 Z" fill="#4a3828" />
    <g filter="url(#paper)">
      <rect x="120" y="668" width="330" height="190" rx="8" fill="#2b2622" />
      <g transform="translate(205,760)"><circle r="62" fill="#4a3a2a" /><circle r="56" fill="#6b4a2e" /><circle r="18" fill="#cfc6b3" /><circle r="5" fill="#14100c" /></g>
      <g transform="translate(365,760)"><circle r="62" fill="#4a3a2a" /><circle r="56" fill="#6b4a2e" /><circle r="18" fill="#cfc6b3" /><circle r="5" fill="#14100c" /></g>
      <rect x="205" y="818" width="160" height="5" fill="#14100c" />
    </g>
    {[560, 720].map(x => <g key={x} filter="url(#paper)" transform={'translate(' + x + ',672)'}>
      <rect width="130" height="86" rx="6" fill="#211c18" /><rect x="8" y="8" width="114" height="62" rx="4" fill={lit ? '#e8c27f' : '#8a7550'} />
      <path d="M18,58 A50,50 0 0 1 112,58" stroke="#3b2a18" strokeWidth="2" fill="none" />
      <rect x="64" y="22" width="3" height="44" fill={INK} transform={'rotate(' + (x === 560 ? -18 : 12) + ' 65 66)'} />
      <text x="65" y="82" textAnchor="middle" fontFamily="Bebas Neue" fontSize="11" letterSpacing="2" fill="#a8916a">VU</text></g>)}
    <g filter="url(#paper)">{Array.from({ length: 8 }, (_, i) => <g key={i} transform={'translate(' + (900 + i * 74) + ',700)'}>
      <rect x="-3" y="0" width="6" height="140" fill="#14100c" /><rect x="-18" y={30 + ((i * 37) % 70)} width="36" height="20" rx="3" fill={i === 3 ? RED : '#cfc6b3'} />
      <circle cx="0" cy="-14" r="11" fill="#3b332b" /></g>)}</g>
    {lamp && <circle cx="1450" cy="560" r="160" fill={AMBER} opacity="0.12" filter="url(#soft)" />}
  </g>
  </svg>
}
export function Door({ open = true }: { open?: boolean }) {
  return <svg className="art" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden>
    <Defs />
    <defs>
      <linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0b1220" /><stop offset="1" stopColor="#2a3a52" /></linearGradient>
      <radialGradient id="street" cx="70%" cy="0%" r="90%"><stop offset="0" stopColor="#f6deb0" stopOpacity="0.7" /><stop offset="0.5" stopColor="#9fb2c8" stopOpacity="0.15" /><stop offset="1" stopColor="#000" stopOpacity="0" /></radialGradient>
      <radialGradient id="sconce" cx="50%" cy="0%" r="100%"><stop offset="0" stopColor="#e9b46a" stopOpacity="0.45" /><stop offset="1" stopColor="#000" stopOpacity="0" /></radialGradient>
      <clipPath id="opening"><rect x="640" y="230" width="320" height="530" /></clipPath>
      <clipPath id="pane"><rect x="690" y="290" width="220" height="170" /></clipPath>
    </defs>
    {/* station corridor, seen from inside */}
    <rect width="1600" height="900" fill="#1f1a16" />
    {Array.from({ length: 14 }, (_, i) => <rect key={i} x="0" y={i * 54 + 30} width="1600" height="2" fill="#29231e" />)}
    <rect y="760" width="1600" height="140" fill="#14110e" />
    <path d="M1240,120 L1300,120 L1290,150 L1250,150 Z" fill="#3a3027" /><path d="M1250,150 L1290,150 L1480,760 L1060,760 Z" fill="url(#sconce)" />
    <path d="M300,120 L360,120 L350,150 L310,150 Z" fill="#3a3027" /><path d="M310,150 L350,150 L540,760 L120,760 Z" fill="url(#sconce)" opacity="0.6" />
    <rect x="610" y="200" width="380" height="575" fill="#2f2720" filter="url(#paper)" />
    <rect x="652" y="150" width="296" height="38" fill="#2a231d" filter="url(#paper)" />
    <text x="800" y="177" textAnchor="middle" fontFamily="Bebas Neue" fontSize="24" letterSpacing="7" fill="#c9b994">RADIO ASHFORD 1340</text>
    {/* the night outside */}
    <g clipPath="url(#opening)">
      <rect x="640" y="230" width="320" height="530" fill="url(#night)" />
      <rect x="640" y="230" width="320" height="530" fill="url(#street)" />
      <defs><linearGradient id="snowbank" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#b9c6d3" stopOpacity="0" /><stop offset="1" stopColor="#b9c6d3" stopOpacity="0.4" /></linearGradient></defs>
      <rect x="640" y="660" width="320" height="100" fill="url(#snowbank)" />
      <Snow n={36} seed={5} />
    </g>
    {open && <>
      <defs><linearGradient id="spill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#9fb2c8" stopOpacity="0.22" /><stop offset="1" stopColor="#9fb2c8" stopOpacity="0" /></linearGradient></defs>
      <path d="M640,760 L960,760 L1180,900 L420,900 Z" fill="url(#spill)" />
      <Fig d={COAT} x={800} y={322} s={0.68} rim={-4} extra={<><path d={FEDORA} fill={INK} /><rect x="-34" y="-40" width="68" height="7" fill="#2a2420" /></>} />
      <path d="M640,230 L640,760 L600,790 L600,214 Z" fill="#3b3128" />
    </>}
    {!open && <g filter="url(#paper)">
      <rect x="640" y="230" width="320" height="530" fill="#4a3b2e" />
      <rect x="664" y="500" width="272" height="230" fill="#43352a" /><rect x="690" y="290" width="220" height="170" fill="#2a3446" />
      <g clipPath="url(#pane)"><rect x="690" y="290" width="220" height="170" fill="url(#street)" />
        <g transform="translate(800,372) scale(0.5)" opacity="0.75"><path d={COAT} fill="#141820" /><path d={FEDORA} fill="#141820" /></g>
        <rect x="690" y="290" width="220" height="170" fill="#cfd8e3" opacity="0.18" /></g>
      <rect x="690" y="372" width="220" height="5" fill="#4a3b2e" />
      <circle cx="925" cy="540" r="10" fill="#b08a4a" /><rect x="918" y="540" width="26" height="8" rx="3" fill="#b08a4a" />
    </g>}
  </svg>
}
export function Reel({ spin, size = 120, dur = 2.4 }: { spin: boolean; size?: number; dur?: number }) {
  // the 7-inch reel, path-traced from above
  return <img src="/plates/reel.webp" width={size} height={size} alt="" draggable={false} className={'reel' + (spin ? ' spin' : '')} style={{ animationDuration: dur + 's' }} aria-hidden />
}
