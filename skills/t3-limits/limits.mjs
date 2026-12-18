import { execFileSync } from 'node:child_process'
import { readFileSync, realpathSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

async function providers() {
  const { T3_TOKEN_FILE, T3_PORT = '3773' } = process.env
  const port = Number(T3_PORT)
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw Error()
  const host = `localhost:${port}`
  const token = T3_TOKEN_FILE ? readFileSync(T3_TOKEN_FILE, 'utf8') :
    execFileSync('t3', ['auth', 'session', 'issue', '--scope', 'orchestration:read',
      '--ttl', '1m', '--token-only'], { encoding: 'utf8', timeout: 10000, stdio: 'pipe' })
  const response = await fetch(`http://${host}/api/auth/websocket-ticket`, {
    method: 'POST', redirect: 'error', signal: AbortSignal.timeout(10000), body: '{}',
    headers: { Authorization: `Bearer ${token.trim()}`, 'Content-Type': 'application/json' }
  })
  if (!response.ok) throw Error()
  const { ticket } = await response.json()
  const query = new URLSearchParams({ wsTicket: ticket, orchestrationProtocol: '2', clientSurface: 'cli' })
  const ws = new WebSocket(`ws://${host}/ws?${query}`)
  let timer
  try {
    return await new Promise((resolve, reject) => {
      timer = setTimeout(reject, 10000)
      ws.onerror = ws.onclose = reject
      ws.onopen = () => ws.send(JSON.stringify({
        _tag: 'Request', id: '1', tag: 'server.getConfig', payload: {}, headers: []
      }))
      ws.onmessage = ({ data }) => {
        try {
          const msg = JSON.parse(data)
          if (msg._tag === 'Ping') ws.send('{"_tag":"Pong"}')
          if (msg.requestId !== '1') return
          if (msg._tag === 'Exit') resolve(msg.exit.value.providers)
          if (msg._tag === 'Chunk') resolve(msg.values[0].providers)
        } catch { reject() }
      }
    })
  } finally {
    clearTimeout(timer)
    ws.close()
  }
}

function utc(value) {
  if (typeof value === 'string' && Number.isFinite(Date.parse(value))) return new Date(value).toISOString()
  return 'unknown'
}

export function report(list, now = Date.now()) {
  const rows = []
  for (const { driver, enabled, usageLimits } of list) {
    const windows = usageLimits?.windows ?? []
    if (!enabled && !windows.length) continue
    rows.push(`${driver} checked ${utc(usageLimits?.checkedAt)}`)
    if (!windows.length) rows.push('  unavailable')
    for (const { id, usedPercent: used, resetsAt } of windows) {
      const reset = utc(resetsAt)
      let left = 'unknown'
      if (Date.parse(reset) <= now) left = 'expired reading'
      else if (Number.isFinite(used) && used >= 0 && used <= 100) left = Math.round(100 - used) + '% left'
      rows.push(`  ${id}  ${left}  reset ${reset}`)
    }
  }
  return rows.join('\n') || 'No provider limits available'
}

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  try {
    console.log(report(await providers()))
  } catch {
    console.error('Limits unavailable. Check Node 22+, the local T3 server and CLI access.')
    process.exitCode = 1
  }
}
