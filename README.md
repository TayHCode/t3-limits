# t3-limits

Ask your agent **“How much weekly quota do I have left?”** It reads the local T3 Code server and reports each provider's remaining percentage and reset time. No screenshots or background process.

## Quickstart

Run the offline checks from the repository root with Python 3.11+.

```sh
python3 -m unittest discover -s tests
```

## Install

With a running local T3 Code server and its CLI on your PATH, clone this repository and run these commands from its root in a POSIX shell. For Claude Code or Antigravity, replace `~/.codex/skills` with `~/.claude/skills` or `~/.gemini/skills`.

```sh
mkdir -p ~/.codex/skills/t3-limits
cp -R SKILL.md scripts ~/.codex/skills/t3-limits/
cp README.md ~/.codex/skills/t3-limits/
cd ~/.codex/skills/t3-limits
python3 -m venv .venv
.venv/bin/python -m pip install 'websockets>=15,<17'
```

Provide a T3 session via `T3_TOKEN_FILE` in the agent environment or create a short-lived read session yourself in a trusted terminal. The following example refuses to overwrite an existing file.

```sh
(umask 077 && set -C && mkdir -p ~/.config/t3-limits && t3 auth session issue --scope orchestration:read --ttl 1h --token-only > ~/.config/t3-limits/token)
.venv/bin/python scripts/limits.py
```

Open a new agent session and ask “Check my T3 limits.” In T3 threads with scheduling tools you can also ask “Check every 30 minutes until I tell you to stop” or “Stop checking T3 limits.” Scheduled turns may consume quota. The session must remain valid for each check. Renew expired credentials yourself.

## Limitations

The reader uses T3's internal server.getConfig protocol on loopback (port 3773, configurable with T3_PORT). It shows the last reported windows on one server. Linked environments, stale readings, missing providers and changes to the protocol can cause differences from the dashboard. Percentages are rounded. This independent project has no affiliation with T3 Code.

## License

MIT. See [LICENSE](LICENSE).
