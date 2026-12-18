# t3-limits

Ask “How much Codex do I have left?” or “Check T3 limits every 30 minutes.”

```sh
npx skills add TayHCode/t3-limits
```

Choose Codex, Claude Code or Antigravity. Open a new session and ask. To install manually, copy [skills/t3-limits](skills/t3-limits) into your agent’s skills directory.

Requires Node 22.4+ and a running local T3 Code server. Each check uses the `t3` CLI to request a one-minute read session, held in memory. Set `T3_TOKEN_FILE` to use an existing session instead. Set `T3_PORT` for a port other than 3773.

## Limitations

T3 reports cached windows for one server. Some providers omit limits. Recurring reports require T3 scheduling tools and consume agent turns. Ask “Stop checking T3 limits” to pause them.
