# AGENTS.md

## Stack
- **Platform:** MikroTik RouterOS (v6.x / v7.x)
- **Languages:** RouterOS Scripting Language (`setup`), Python 3 stdlib (`wizard.py`), static HTML/CSS/JS (`hotspot/`)

## Commands
- **Compile check (`wizard.py`):** `python3 -m py_compile wizard.py`
- **Verify template defaults:** `python3 wizard.py --defaults -o setup.custom.rsc`
- **Verify example config:** `python3 wizard.py --config wizard.example.json -o setup.custom.rsc`
- **Interactive wizard:** `python3 wizard.py`
- **Deploy on RouterOS:** `/import setup.custom.rsc verbose=yes`

## Conventions
- Follow `.editorconfig`: UTF-8, LF line endings, 4-space indentation, final newline, trim trailing whitespace (disabled for `.md`).
- Keep `setup` and `wizard.example.json` free of real credentials, MAC addresses, or private IPs.
- Put all real credentials and device lists in untracked `wizard.local.json` (gitignored via `*.local.json`).

## Do-Not-Touch Zones
- Never commit `wizard.local.json`, `*.local.rsc`, `*.custom.rsc`, `*.backup`, `*.log`, or `.agents/mcp_config.json`.
- Never put production RouterOS passwords, PPPoE secrets, or SSH keys in tracked files.
