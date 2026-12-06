# router-script

MikroTik RouterOS automation script and interactive CLI wizard for dual-WAN PCC load balancing, recursive failover, Hotspot captive portal management, firewall hardening, and scheduled maintenance scripts.

## Features

- **Multi-WAN Management:** PPPoE and static WAN configurations with recursive canary health checks (`1.1.1.1`, `9.9.9.9`) and Netwatch monitoring.
- **PCC Load Balancing & Failover:** 2-way Per-Connection Classifier (`both-addresses`) across `InternalClients` (`LAN` + `HotSpot`) with distance-2 fallback routes in each policy-routing table.
- **LAN & Hotspot Management:** Integrated DHCP servers, IP pools, static server leases, Hotspot profiles, and cross-VLAN access lists.
- **Captive Portal Theme:** Custom Adommo-branded HTML/CSS/asset bundle in [`hotspot/`](hotspot/).
- **Security Hardening:** Scoped FastTrack (`connection-mark=no-mark`), WAN-scoped SYN flood and port scanner mitigation, and LAN/HotSpot isolation.
- **Interactive CLI Wizard:** Zero-dependency Python 3 wizard ([`wizard.py`](wizard.py)) to generate customized `.rsc` scripts from untracked local JSON configs.

## Quickstart

### Prerequisites

- MikroTik RouterBOARD or Cloud Hosted Router (CHR) running RouterOS v6.x or v7.x.
- Python 3.10+ (for `wizard.py`, stdlib only).

### Deployment

#### Option A: Interactive Setup Wizard (Recommended)

1. **Create your local untracked config:**
   ```bash
   cp wizard.example.json wizard.local.json
   # Edit wizard.local.json with your real WAN/PPPoE credentials, MACs, and Hotspot users
   ```
   *(Files matching `*.local.json`, `*.local.rsc`, and `*.custom.rsc` are gitignored.)*

2. **Generate (and optionally upload) your customized script:**
   ```bash
   python3 wizard.py --config wizard.local.json
   ```
   To also upload `setup.custom.rsc` and [`hotspot/`](hotspot/) via SCP:
   ```bash
   python3 wizard.py --config wizard.local.json --upload-hotspot --host 192.168.88.1 --port 22 --user admin
   ```

3. **Execute on RouterOS:**
   ```routeros
   /import setup.custom.rsc verbose=yes
   ```

#### Option B: Direct Script Edit

1. Customize the `:global` variables at the top of [`setup`](setup).
2. Upload `setup` (and [`hotspot/`](hotspot/) if using the captive portal theme) to the router.
3. Run `/import setup verbose=yes` in the RouterOS terminal.

## Project Structure

```
router-script/
├── .editorconfig         # Formatting rules
├── .gitignore            # Git ignore rules
├── .github/              # Issue and PR templates
├── AGENTS.md             # Agent instructions and commands
├── CHANGELOG.md          # Release history
├── CLAUDE.md             # Pointer to AGENTS.md
├── GEMINI.md             # Pointer to AGENTS.md
├── LICENSE               # MIT License
├── README.md             # Quickstart and overview
├── SECURITY.md           # Security policy
├── docs/                 # Architecture, product scope, security, testing, and ADRs
│   ├── ARCHITECTURE.md
│   ├── BRAND.md
│   ├── DECISIONS.md
│   ├── DESIGN.md
│   ├── PRODUCT.md
│   ├── SECURITY.md
│   └── TESTING.md
├── hotspot/              # Captive portal HTML, CSS, and brand assets
├── setup                 # Core RouterOS configuration script
├── wizard.example.json   # Masked template for wizard configuration
└── wizard.py             # Interactive CLI setup wizard
```

## 📚 Documentation

- 🤖 **For AI Coding Agents:** [AGENTS.md](AGENTS.md)
- 🏗️ **Architecture:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 🎨 **Brand & Design:** [docs/BRAND.md](docs/BRAND.md) and [docs/DESIGN.md](docs/DESIGN.md)
- ⚖️ **Decision Log:** [docs/DECISIONS.md](docs/DECISIONS.md)
- 🎯 **Product Scope:** [docs/PRODUCT.md](docs/PRODUCT.md)
- 🛡️ **Security Policy & Model:** [SECURITY.md](SECURITY.md) and [docs/SECURITY.md](docs/SECURITY.md)
- 🧪 **Testing Guide:** [docs/TESTING.md](docs/TESTING.md)

## 🐛 Issues & Troubleshooting

See [REPORTING.md](REPORTING.md) before opening a bug report or feature request.

## 🤝 Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## ⭐ Support Us

- ⭐ **Star this repository** to help others discover the project.
- ☕ **Support Our Work** — [Donate](https://asifiqbal.rocks/donation?utm_source=router_script&utm_medium=github_readme&utm_campaign=readme&ref=router-script-readme) to help us maintain and grow our open-source projects.

## 📄 License

This project is licensed under the [MIT License](LICENSE).
