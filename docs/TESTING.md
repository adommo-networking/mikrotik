# TESTING.md

## Local Verification (`wizard.py`)

Run from the repository root (commands owned by [AGENTS.md](../AGENTS.md)):

```bash
python3 -B -m py_compile wizard.py
python3 -B wizard.py --defaults -o setup.custom.rsc
python3 -B wizard.py --config wizard.example.json -o setup.custom.rsc
```

## RouterOS Verification

1. **Syntax & Import:**
   ```routeros
   /import setup.custom.rsc verbose=yes
   ```
2. **Recursive Failover:**
   - Verify `/ip route print` shows active `0.0.0.0/0` routes via `1.1.1.1` / `9.9.9.9` and standby `distance=2` fallbacks.
   - Verify `/tool netwatch print` shows both canary hosts `up`.
   - Disable the primary WAN interface temporarily and confirm traffic fails over to the secondary gateway within `check-gateway=ping` / Netwatch intervals.
3. **PCC Load Balancing:**
   - Check `/ip firewall mangle print stats` to confirm both `both-addresses:2/0` and `both-addresses:2/1` rules increment for `InternalClients`.
4. **Hotspot Captive Portal:**
   - Connect a client to the guest Wi-Fi (`10.1.0.0/24`), open `http://10.1.0.1/login`, sign in, and verify **Disconnect** on `/status` terminates the session in `/ip hotspot active`.
