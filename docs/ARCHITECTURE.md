# ARCHITECTURE.md

## Overview

```
+-------------------------------------------------------------------+
|  wizard.py + wizard.local.json (local, untracked)                 |
|      └── renders setup template ──▶ setup.custom.rsc              |
+-------------------------------------------------------------------+
                                │  SCP / /import
                                ▼
+-------------------------------------------------------------------+
|  MikroTik RouterOS (setup / setup.custom.rsc + hotspot/)          |
|                                                                   |
|  WANs (PPPoE / Static)                                            |
|    ├── WAN 1 (canary 1.1.1.1/32, distance 1)                      |
|    └── WAN 2 (canary 9.9.9.9/32, distance 2)                      |
|                                                                   |
|  Mangle & Routing                                                 |
|    ├── InternalClients (LAN + HotSpot) ─▶ 2-way PCC (2/0, 2/1)    |
|    ├── services-* ─▶ pinned ISP routing table                     |
|    └── route_* tables ─▶ primary (dist 1) + fallback (dist 2)     |
|                                                                   |
|  Segments                                                         |
|    ├── bridge LAN (192.168.88.0/24)                               |
|    └── bridge wLAN / HotSpot (10.1.0.0/24, portal at 10.1.0.1)    |
+-------------------------------------------------------------------+
```

## Components

- `setup`: Monolithic RouterOS `.rsc` provisioning script parameterized by `:global` variables.
- `wizard.py`: Python 3 stdlib CLI that patches `:global` blocks in `setup` from `wizard.example.json` / `wizard.local.json` and optionally uploads via `scp`.
- `hotspot/`: Captive portal HTML/CSS/JS/SVG/PNG assets deployed to `/hotspot` on the router.
