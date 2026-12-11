// Anonymous gameplay events (no personal data): POSTed to the server, which writes them to its log.
const sid = Math.random().toString(36).slice(2, 10)
export function log(e: string, d: Record<string, unknown> = {}) {
  try {
    const body = JSON.stringify({ sid, e, t: Math.round(performance.now()), w: window.innerWidth, ...d })
    if (navigator.sendBeacon) navigator.sendBeacon('/api/ev', new Blob([body], { type: 'application/json' }))
    else fetch('/api/ev', { method: 'POST', body, keepalive: true }).catch(() => {})
  } catch { /* never block play */ }
}
