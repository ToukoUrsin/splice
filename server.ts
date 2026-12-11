// Static server for SPLICE + an anonymous event log (stdout). No personal data is stored.
const root = import.meta.dir + '/dist'
const gz = new Map<string, Uint8Array>()
const textish = /\.(js|css|html|json|svg)$/
async function serveFile(path: string, req: Request): Promise<Response | null> {
  const f = Bun.file(root + path)
  if (!(await f.exists())) return null
  const headers: Record<string, string> = { 'content-type': f.type, 'cache-control': path.startsWith('/assets/') ? 'public, max-age=31536000, immutable' : path === '/index.html' ? 'no-cache' : 'public, max-age=86400' }
  if (textish.test(path) && (req.headers.get('accept-encoding') || '').includes('gzip')) {
    let b = gz.get(path); if (!b) { b = Bun.gzipSync(new Uint8Array(await f.arrayBuffer())); gz.set(path, b) }
    headers['content-encoding'] = 'gzip'; headers['vary'] = 'accept-encoding'
    return new Response(b, { headers })
  }
  return new Response(f, { headers })
}
Bun.serve({
  port: Number(process.env.PORT || 8080),
  async fetch(req) {
    const url = new URL(req.url)
    if (url.pathname === '/api/ev' && req.method === 'POST') {
      try { const t = (await req.text()).slice(0, 4000); const j = JSON.parse(t); console.log(JSON.stringify({ ts: new Date().toISOString(), ev: j })) } catch {}
      return new Response(null, { status: 204 })
    }
    if (url.pathname === '/healthz') return new Response('ok')
    let p = decodeURIComponent(url.pathname); if (p.includes('..')) return new Response('no', { status: 400 })
    if (p === '/') p = '/index.html'
    return (await serveFile(p, req)) || (await serveFile('/index.html', req))!
  },
})
console.log('splice up')
