#!/usr/bin/env python3
"""Interactive CLI setup wizard for generating a customized MikroTik RouterOS script."""

from __future__ import annotations

import argparse
import getpass
import ipaddress
import json
import re
import subprocess
import sys
from pathlib import Path

BASE_SETUP_PATH = Path(__file__).resolve().parent / "setup"
LOCAL_CONFIG_PATH = Path(__file__).resolve().parent / "wizard.local.json"
HOTSPOT_DIR = Path(__file__).resolve().parent / "hotspot"


def escape_ros(value: str) -> str:
    """Escape backslashes and double quotes for RouterOS string literals."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def prompt_str(label: str, default: str = "", required: bool = True) -> str:
    """Prompt for a string value with an optional default."""
    suffix = f" [{default}]" if default else ""
    while True:
        raw = input(f"{label}{suffix}: ").strip()
        val = raw if raw else default
        if val or not required:
            return val
        print("  Value is required.")


def prompt_secret(label: str, default: str = "") -> str:
    """Prompt for a secret without echoing characters."""
    suffix = " [keep current]" if default else ""
    while True:
        raw = getpass.getpass(f"{label}{suffix}: ")
        val = raw if raw else default
        if val:
            return val
        print("  Secret cannot be empty.")


def prompt_yes_no(label: str, default: str = "yes") -> str:
    """Prompt for yes/no and return 'yes' or 'no'."""
    d = "y" if default == "yes" else "n"
    while True:
        raw = input(f"{label} (y/n) [{d}]: ").strip().lower()
        if not raw:
            return default
        if raw in ("y", "yes"):
            return "yes"
        if raw in ("n", "no"):
            return "no"
        print("  Please enter y or n.")


def prompt_ipv4(label: str, default: str) -> str:
    """Prompt for a valid IPv4 address."""
    while True:
        val = prompt_str(label, default=default)
        try:
            ipaddress.IPv4Address(val)
            return val
        except ipaddress.AddressValueError:
            print(f"  Invalid IPv4 address: {val}")


def prompt_cidr(label: str, default: str) -> str:
    """Prompt for a valid IPv4 CIDR."""
    while True:
        val = prompt_str(label, default=default)
        try:
            ipaddress.IPv4Network(val, strict=False)
            return val
        except ValueError:
            print(f"  Invalid IPv4 CIDR: {val}")


def prompt_int(label: str, default: int, minimum: int = 1, maximum: int = 65535) -> int:
    """Prompt for an integer within [minimum, maximum]."""
    while True:
        raw = prompt_str(label, default=str(default))
        try:
            num = int(raw)
            if minimum <= num <= maximum:
                return num
        except ValueError:
            pass
        print(f"  Enter an integer between {minimum} and {maximum}.")


def default_config() -> dict:
    """Return masked/anonymized default wizard configuration."""
    return {
        "router_name": "edge-router",
        "time_zone": "UTC",
        "test_setup": "no",
        "enable_wifi": "no",
        "wifi_ssid": "guest-wifi",
        "lan_ports": ["port1", "port2", "port3"],
        "lan_address": "192.168.88.0/24",
        "dns_servers": ["8.8.4.4", "8.8.8.8"],
        "system_users": [
            {
                "user": "admin_user",
                "password": "secure_admin_password",
                "group": "full",
            }
        ],
        "router_services": [
            {"port": 80, "service": "www"},
            {"port": 8728, "service": "api"},
            {"port": 8291, "service": "winbox"},
            {"port": 22, "service": "ssh"},
        ],
        "lan_servers": [
            {
                "name": "server1",
                "ip": "192.168.88.100",
                "destinations": "80,443",
                "targets": "80,443",
                "client": "1:02:00:00:00:00:01",
                "mac": "02:00:00:00:00:01",
            }
        ],
        "wans": [
            {
                "name": "isp1",
                "ip": "203.0.113.10",
                "address": "203.0.113.10/32",
                "gateway": "198.51.100.1",
                "canary": "1.1.1.1",
                "threshold": "30000000",
                "service": ["192.0.2.10"],
                "failover": "1.1.1.1",
                "pppoe_user": "isp_username_1",
                "pppoe_password": "isp_password_1",
            },
            {
                "name": "isp2",
                "ip": "203.0.113.20",
                "address": "203.0.113.20/32",
                "gateway": "198.51.100.2",
                "canary": "9.9.9.9",
                "threshold": "30000000",
                "service": ["192.0.2.0/24"],
                "failover": "9.9.9.9",
                "pppoe_user": "isp_username_2",
                "pppoe_password": "isp_password_2",
            },
        ],
        "enable_hotspot": "yes",
        "hotspot": [
            {
                "address": "10.1.0.1/24",
                "gateway": "10.1.0.0",
                "ippool": "10.1.0.2-10.1.0.254",
                "dns": "guest.local",
                "dhcp": {"address": "10.1.0.0/24", "gateway": "10.1.0.1"},
                "profiles": [
                    {
                        "name": "PC Users",
                        "addresslist": "HotSpotPC",
                        "users": [
                            {
                                "name": "02:00:00:00:01:01",
                                "password": "02:00:00:00:01:01",
                                "clientid": "1:02:00:00:00:01:01",
                                "address": "10.1.0.150",
                                "comment": "Workstation 1",
                            }
                        ],
                    }
                ],
            }
        ],
        "enable_snmp": "yes",
        "snmp": {"contact": "admin@example.com", "location": "Office HQ"},
        "access_lists": [
            {
                "list": "HotSpotAllowed",
                "address": "192.168.88.100",
                "comment": "Allow server1 to access HotSpot devices",
            },
            {
                "list": "LANDevice",
                "address": "192.168.88.100",
                "comment": "Accessible LAN server",
            },
            {
                "list": "LANAllowed",
                "address": "10.1.0.150",
                "comment": "Allow workstation to access LAN devices",
            },
        ],
    }


def collect_interactive(base_cfg: dict | None = None) -> dict:
    """Collect router configuration interactively from stdin."""
    cfg = base_cfg if base_cfg is not None else default_config()
    print("\n=== MikroTik RouterOS Setup Wizard ===\n")

    print("[1/6] Router Identity & Wireless")
    cfg["router_name"] = prompt_str("Router identity", cfg["router_name"])
    cfg["test_setup"] = prompt_yes_no("Test setup mode (auto-revert)", cfg.get("test_setup", "no"))
    cfg["enable_wifi"] = prompt_yes_no("Enable built-in Wi-Fi radio", cfg["enable_wifi"])
    cfg["wifi_ssid"] = prompt_str("Wi-Fi SSID", cfg["wifi_ssid"])
    cfg["enable_hotspot"] = prompt_yes_no("Enable Hotspot captive portal", cfg["enable_hotspot"])

    print("\n[2/6] Admin Account")
    first_user = cfg["system_users"][0]
    first_user["user"] = prompt_str("Admin username", first_user["user"])
    first_user["password"] = prompt_secret("Admin password", first_user["password"])

    print("\n[3/6] LAN, Ports & DNS")
    cfg["lan_address"] = prompt_cidr("LAN subnet (CIDR)", cfg["lan_address"])
    ports_raw = prompt_str("LAN ports (comma-separated)", ",".join(cfg["lan_ports"]))
    cfg["lan_ports"] = [p.strip() for p in ports_raw.split(",") if p.strip()]
    dns_raw = prompt_str("Upstream DNS servers (comma-separated)", ",".join(cfg["dns_servers"]))
    cfg["dns_servers"] = [d.strip() for d in dns_raw.split(",") if d.strip()]

    print("\n[4/6] WAN Connections")
    wan_count = prompt_int("Number of WAN connections", len(cfg["wans"]), minimum=1, maximum=8)
    wans = []
    defaults = cfg["wans"]
    for idx in range(wan_count):
        print(f"\n  --- WAN #{idx + 1} ---")
        d = defaults[idx] if idx < len(defaults) else {
            "name": f"wan{idx + 1}",
            "ip": "0.0.0.0",
            "address": "0.0.0.0/32",
            "gateway": "10.0.0.1",
            "canary": "1.1.1.1",
            "threshold": "30000000",
            "service": [],
            "failover": "1.1.1.1",
            "pppoe_user": "",
            "pppoe_password": "",
        }
        name = prompt_str("  WAN name (alphanumeric, e.g. dot)", d["name"])
        use_pppoe = prompt_yes_no("  Use PPPoE", "yes" if d["pppoe_user"] else "no")
        if use_pppoe == "yes":
            pppoe_user = prompt_str("  PPPoE username", d["pppoe_user"])
            pppoe_pass = prompt_secret("  PPPoE password", d["pppoe_password"])
            ip_addr = d["ip"]
            addr_cidr = d["address"]
        else:
            pppoe_user = ""
            pppoe_pass = ""
            addr_cidr = prompt_cidr("  Static WAN IP/CIDR", d["address"])
            ip_addr = addr_cidr.split("/")[0]
        gw = prompt_ipv4("  WAN gateway IP", d["gateway"])
        canary = prompt_ipv4("  Recursive health-check canary IP", d["canary"])
        svc_raw = prompt_str(
            "  ISP service IPs/CIDRs (comma-separated, optional)",
            ",".join(d["service"]),
            required=False,
        )
        services = [s.strip() for s in svc_raw.split(",") if s.strip()]
        wans.append({
            "name": name,
            "ip": ip_addr,
            "address": addr_cidr,
            "gateway": gw,
            "canary": canary,
            "threshold": d["threshold"],
            "service": services,
            "failover": canary,
            "pppoe_user": pppoe_user,
            "pppoe_password": pppoe_pass,
        })
    cfg["wans"] = wans

    print("\n[5/6] SNMP")
    cfg["enable_snmp"] = prompt_yes_no("Enable SNMP", cfg.get("enable_snmp", "yes"))
    if cfg["enable_snmp"] == "yes":
        cfg["snmp"]["contact"] = prompt_str("SNMP contact", cfg["snmp"]["contact"])
        cfg["snmp"]["location"] = prompt_str("SNMP location", cfg["snmp"]["location"])
    return cfg


def render_wan_config(wans: list[dict]) -> str:
    """Format :global wanConfig dictionary."""
    blocks = []
    for w in wans:
        svc_items = ";".join(f'"{escape_ros(s)}"' for s in w["service"])
        block = (
            "    { \\\n"
            f'        name="{escape_ros(w["name"])}"; \\\n'
            f'        ip="{escape_ros(w["ip"])}"; \\\n'
            f'        address="{escape_ros(w["address"])}"; \\\n'
            f'        gateway="{escape_ros(w["gateway"])}"; \\\n'
            f'        canary="{escape_ros(w["canary"])}"; \\\n'
            f'        threshold="{escape_ros(w["threshold"])}"; \\\n'
            f'        service={{{svc_items}}}; \\\n'
            f'        failover="{escape_ros(w["failover"])}"; \\\n'
            "        pppoe={ \\\n"
            f'            user="{escape_ros(w["pppoe_user"])}"; \\\n'
            f'            password="{escape_ros(w["pppoe_password"])}"; \\\n'
            '            peerdns="no"; \\\n'
            '            defaultroute="no" \\\n'
            "        } \\\n"
            "    }"
        )
        blocks.append(block)
    return ":global wanConfig { \\\n" + "; \\\n".join(blocks) + " \\\n}"


def render_wan_dns(dns_servers: list[str]) -> str:
    """Format :global wanDNS list."""
    items = "; \\\n".join(f'    "{escape_ros(d)}"' for d in dns_servers)
    return ":global wanDNS { \\\n" + items + " \\\n}"


def render_lan_ports(ports: list[str]) -> str:
    """Format :global lanPorts list."""
    items = ";".join(f'"{escape_ros(p)}"' for p in ports)
    return f":global lanPorts {{{items}}}"


def render_server_config(servers: list[dict]) -> str:
    """Format :global serverConfig dictionary."""
    blocks = []
    for s in servers:
        blocks.append(
            "    { \\\n"
            f'        name="{escape_ros(s["name"])}"; \\\n'
            f'        ip="{escape_ros(s["ip"])}"; \\\n'
            f'        destinations="{escape_ros(s["destinations"])}"; \\\n'
            f'        targets="{escape_ros(s["targets"])}"; \\\n'
            f'        client="{escape_ros(s["client"])}"; \\\n'
            f'        mac="{escape_ros(s["mac"])}" \\\n'
            "    }"
        )
    return ":global serverConfig { \\\n" + "; \\\n".join(blocks) + " \\\n}"


def render_router_services(services: list[dict]) -> str:
    """Format :global routerServices dictionary."""
    blocks = []
    for svc in services:
        blocks.append(
            "    { \\\n"
            f'        port={int(svc["port"])}; \\\n'
            f'        service="{escape_ros(svc["service"])}" \\\n'
            "    }"
        )
    return ":global routerServices { \\\n" + "; \\\n".join(blocks) + " \\\n}"


def render_system_users(users: list[dict]) -> str:
    """Format :global systemUsers dictionary."""
    blocks = []
    for u in users:
        blocks.append(
            "    { \\\n"
            f'        user="{escape_ros(u["user"])}"; \\\n'
            f'        password="{escape_ros(u["password"])}"; \\\n'
            f'        group="{escape_ros(u.get("group", "full"))}" \\\n'
            "    }"
        )
    return ":global systemUsers { \\\n" + "; \\\n".join(blocks) + " \\\n}"


def render_hotspot_config(hotspots: list[dict]) -> str:
    """Format :global hotSpotConfig dictionary."""
    hs_blocks = []
    for hs in hotspots:
        prof_blocks = []
        for prof in hs.get("profiles", []):
            user_blocks = []
            for u in prof.get("users", []):
                fields = [
                    f'                        name="{escape_ros(u["name"])}"; \\',
                    f'                        password="{escape_ros(u["password"])}"; \\',
                ]
                if u.get("clientid"):
                    fields.append(f'                        clientid="{escape_ros(u["clientid"])}"; \\')
                if u.get("address"):
                    fields.append(f'                        address="{escape_ros(u["address"])}"; \\')
                fields.append(f'                        comment="{escape_ros(u.get("comment", ""))}" \\')
                user_blocks.append("                    { \\\n" + "\n".join(fields) + "\n                    }")
            users_str = "; \\\n".join(user_blocks)
            prof_blocks.append(
                "            { \\\n"
                f'                name="{escape_ros(prof["name"])}"; \\\n'
                f'                addresslist="{escape_ros(prof["addresslist"])}"; \\\n'
                "                users={ \\\n"
                f"{users_str} \\\n"
                "                } \\\n"
                "            }"
            )
        profs_str = "; \\\n".join(prof_blocks)
        dhcp = hs["dhcp"]
        hs_blocks.append(
            "    { \\\n"
            f'        address="{escape_ros(hs["address"])}"; \\\n'
            f'        gateway="{escape_ros(hs["gateway"])}"; \\\n'
            f'        ippool="{escape_ros(hs["ippool"])}"; \\\n'
            f'        dns="{escape_ros(hs.get("dns", ""))}"; \\\n'
            "        dhcp={ \\\n"
            f'            address="{escape_ros(dhcp["address"])}"; \\\n'
            f'            gateway="{escape_ros(dhcp["gateway"])}" \\\n'
            "        }; \\\n"
            "        profiles={ \\\n"
            f"{profs_str} \\\n"
            "        } \\\n"
            "    }"
        )
    return ":global hotSpotConfig { \\\n" + "; \\\n".join(hs_blocks) + " \\\n}"


def render_snmp_config(snmp: dict) -> str:
    """Format :global snmpConfig dictionary."""
    return (
        ":global snmpConfig { \\\n"
        f'    contact="{escape_ros(snmp["contact"])}"; \\\n'
        f'    location="{escape_ros(snmp["location"])}" \\\n'
        "}"
    )


def render_access_lists(entries: list[dict]) -> str:
    """Format :global accessLists dictionary."""
    blocks = []
    for entry in entries:
        blocks.append(
            "    { \\\n"
            f'        list="{escape_ros(entry["list"])}"; \\\n'
            f'        address="{escape_ros(entry["address"])}"; \\\n'
            f'        comment="{escape_ros(entry.get("comment", ""))}" \\\n'
            "    }"
        )
    return ":global accessLists { \\\n" + "; \\\n".join(blocks) + " \\\n}"


def generate_script(template_text: str, cfg: dict) -> str:
    """Replace all global configuration blocks in the setup template."""
    out = template_text
    replacements = [
        (r":global wanConfig \{.*?\n\}", render_wan_config(cfg["wans"]), re.DOTALL),
        (r":global wanDNS \{.*?\n\}", render_wan_dns(cfg["dns_servers"]), re.DOTALL),
        (r':global routerName "[^"]*"', f':global routerName "{escape_ros(cfg["router_name"])}"', 0),
        (r':global timeZone "[^"]*"', f':global timeZone "{escape_ros(cfg.get("time_zone", "UTC"))}"', 0),
        (r':global testSetup "[^"]*"', f':global testSetup "{cfg.get("test_setup", "no")}"', 0),
        (r':global enableWifi "[^"]*"', f':global enableWifi "{cfg["enable_wifi"]}"', 0),
        (r':global wifiSSID "[^"]*"', f':global wifiSSID "{escape_ros(cfg["wifi_ssid"])}"', 0),
        (r":global lanPorts \{[^\n]*\}", render_lan_ports(cfg["lan_ports"]), 0),
        (r':global lanAddress "[^"]*"', f':global lanAddress "{escape_ros(cfg["lan_address"])}"', 0),
        (r":global serverConfig \{.*?\n\}", render_server_config(cfg["lan_servers"]), re.DOTALL),
        (r":global routerServices \{.*?\n\}", render_router_services(cfg["router_services"]), re.DOTALL),
        (r":global systemUsers \{.*?\n\}", render_system_users(cfg["system_users"]), re.DOTALL),
        (r':global enableHotSpot "[^"]*"', f':global enableHotSpot "{cfg["enable_hotspot"]}"', 0),
        (r":global hotSpotConfig \{.*?\n\}", render_hotspot_config(cfg["hotspot"]), re.DOTALL),
        (r':global enableSNMP "[^"]*"', f':global enableSNMP "{cfg.get("enable_snmp", "yes")}"', 0),
        (r":global snmpConfig \{.*?\n\}", render_snmp_config(cfg["snmp"]), re.DOTALL),
        (r":global accessLists \{.*?\n\}", render_access_lists(cfg.get("access_lists", [])), re.DOTALL),
    ]
    for pattern, repl, flags in replacements:
        out, count = re.subn(pattern, repl, out, count=1, flags=flags)
        if count != 1:
            raise RuntimeError(f"Failed to match template block: {pattern}")
    return out


def load_config_file(config_path: Path) -> dict:
    """Load wizard configuration JSON, merging over defaults."""
    cfg = default_config()
    loaded = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ValueError("Config JSON must be an object.")
    cfg.update(loaded)
    return cfg


def upload_to_router(
    output_path: Path,
    upload_hotspot: bool = False,
    host: str | None = None,
    port: int | None = None,
    user: str | None = None,
    key: str | None = None,
) -> None:
    """Upload generated script (and optionally hotspot/ theme) to RouterOS via SCP."""
    host = host or prompt_ipv4("Router IP", "192.168.88.1")
    port = port or prompt_int("SSH port", 22)
    user = user or prompt_str("SSH user", "admin")
    key = key or prompt_str("SSH identity file", str(Path.home() / ".ssh/id_rsa"))
    scp_base = [
        "scp",
        "-O",
        "-P",
        str(port),
        "-i",
        key,
        "-o",
        "IdentitiesOnly=yes",
        "-o",
        "PubkeyAcceptedAlgorithms=+ssh-rsa",
    ]
    print(f"Uploading {output_path.name} to {user}@{host}:/{output_path.name} ...")
    subprocess.run([*scp_base, str(output_path), f"{user}@{host}:/{output_path.name}"], check=True)
    if upload_hotspot:
        if not HOTSPOT_DIR.is_dir():
            raise FileNotFoundError(f"Hotspot directory not found at {HOTSPOT_DIR}")
        print(f"Uploading {HOTSPOT_DIR.name}/ to {user}@{host}:/hotspot ...")
        subprocess.run([*scp_base, "-r", str(HOTSPOT_DIR), f"{user}@{host}:/"], check=True)
    print(f"Uploaded. Run `/import {output_path.name} verbose=yes` on the router to apply.")


def maybe_upload(output_path: Path, upload_hotspot: bool = False) -> None:
    """Optionally upload generated script (and hotspot theme) to a MikroTik router via SCP."""
    if prompt_yes_no("\nUpload generated script to router via SCP", "no") != "yes":
        return
    if not upload_hotspot:
        upload_hotspot = prompt_yes_no("Also upload hotspot/ captive portal theme", "no") == "yes"
    upload_to_router(output_path, upload_hotspot=upload_hotspot)


def main() -> int:
    parser = argparse.ArgumentParser(description="Interactive MikroTik RouterOS setup wizard.")
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        help="Path to a JSON config file (e.g. wizard.local.json)",
    )
    parser.add_argument(
        "--save-config",
        type=Path,
        help="Save collected answers to a JSON config file (e.g. wizard.local.json)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="setup.custom.rsc",
        help="Output .rsc file path (default: setup.custom.rsc)",
    )
    parser.add_argument(
        "--defaults",
        action="store_true",
        help="Generate script non-interactively using built-in defaults",
    )
    parser.add_argument(
        "--upload-hotspot",
        action="store_true",
        help="Include hotspot/ captive portal theme when uploading via SCP",
    )
    parser.add_argument("--host", help="Router IP for SCP upload (with --upload-hotspot)")
    parser.add_argument("--port", type=int, help="Router SSH port for SCP upload")
    parser.add_argument("--user", help="Router SSH username for SCP upload")
    parser.add_argument("--key", help="SSH identity file for SCP upload")
    args = parser.parse_args()

    if not BASE_SETUP_PATH.is_file():
        print(f"Error: Base template not found at {BASE_SETUP_PATH}", file=sys.stderr)
        return 1

    if args.config:
        cfg = load_config_file(args.config)
    elif args.defaults:
        cfg = default_config()
    else:
        base_cfg = None
        if LOCAL_CONFIG_PATH.is_file():
            print(f"Loading defaults from {LOCAL_CONFIG_PATH.name} ...")
            base_cfg = load_config_file(LOCAL_CONFIG_PATH)
        cfg = collect_interactive(base_cfg)

    if args.save_config:
        args.save_config.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        print(f"Saved config to {args.save_config}")

    output_path = Path(args.output)
    if not args.defaults and not args.config:
        chosen = prompt_str("\n[6/6] Output script path", str(output_path))
        output_path = Path(chosen)

    rendered = generate_script(BASE_SETUP_PATH.read_text(encoding="utf-8"), cfg)
    output_path.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"\nGenerated {output_path} ({len(rendered.splitlines())} lines).")

    if args.host or (args.upload_hotspot and (args.config or args.defaults)):
        upload_to_router(
            output_path,
            upload_hotspot=args.upload_hotspot,
            host=args.host,
            port=args.port,
            user=args.user,
            key=args.key,
        )
    elif not args.defaults and not args.config:
        maybe_upload(output_path, upload_hotspot=args.upload_hotspot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
