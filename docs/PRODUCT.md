# PRODUCT.md

## Product

A self-contained MikroTik RouterOS configuration script (`setup`), interactive Python 3 CLI generator (`wizard.py`), and custom Hotspot captive portal theme (`hotspot/`) for dual-WAN load balancing, recursive failover, and LAN/HotSpot segmentation.

## Target User

Network engineers, home-lab operators, and system integrators deploying MikroTik edge routers with multi-WAN failover and guest Wi-Fi portals.

## In Scope

- Dual-WAN PPPoE and static IP provisioning with recursive canary health checks
- 2-way PCC load balancing across `InternalClients` (`LAN` + `HotSpot`)
- LAN subnetting, DHCP server, static server leases, and port forwarding
- Hotspot captive portal server, profiles, users, and custom Adommo theme (`hotspot/`)
- Firewall hardening (WAN-scoped SYN flood / port scan mitigation, FastTrack `no-mark` scoping, LAN/HotSpot isolation)
- CLI wizard (`wizard.py`) generating customized `.rsc` scripts from untracked `wizard.local.json`

## Explicitly Out of Scope

- Dynamic routing protocols (BGP, OSPF)
- Cloud controller or multi-router fleet orchestration
- Non-RouterOS targets
