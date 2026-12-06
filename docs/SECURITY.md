# SECURITY.md

## Hard Rules

- **No secrets in tracked files:** Never commit `wizard.local.json`, `*.local.rsc`, `*.custom.rsc`, `*.backup`, `*.log`, or `.agents/mcp_config.json`.
- **Input firewall always drops WAN:** Keep `defconf: drop all not coming from LAN` enabled in production; use VPN or IP-restricted rules for remote administration.
- **WAN-scoped threat detection:** `SynFlooders` and `PortScanners` detection rules must match `in-interface-list=WAN` and sit above `defconf: drop all not coming from LAN`.
- **FastTrack scoping:** `defconf: fasttrack` must include `connection-mark=no-mark` so policy-routed and sticky connections are not bypassed.
- **LAN / HotSpot isolation:** Cross-segment traffic between `LAN` and `HotSpot` is dropped by default and permitted only via explicit allow lists (`HotSpotAllowed`, `LANAllowed`, `LANDevice`).

## Threat Model

| Surface | Control | Implementation |
|---|---|---|
| WAN → Router (`input`) | Drop all non-LAN + SYN/port-scan rate limits | `setup` `# Scope FastTrack & Block` |
| WAN → LAN (`forward`) | Drop non-DSTNATed WAN + drop `PortScanners` | `setup` `# Block :: Port Scanners` |
| HotSpot → LAN (`forward`) | Explicit allow lists + default drop | `setup` `# HotSpot Filters` |
| Management services | Custom ports, `api`/`api-ssl`/`ftp`/`telnet` disabled, MAC server disabled | `setup` `# Other Settings` |

See [SECURITY.md](../SECURITY.md) for vulnerability reporting instructions.
