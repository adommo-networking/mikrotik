# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in this repository (such as an exposed credential, firewall bypass, or unsafe script default), please do not open a public issue with sensitive details. Report it privately to the repository maintainers via GitHub Security Advisories or direct contact.

For the firewall threat model and hard rules, see [docs/SECURITY.md](docs/SECURITY.md).

## Security Practices

- Never commit `wizard.local.json`, `*.local.rsc`, `*.custom.rsc`, `*.backup`, `*.log`, or `.agents/mcp_config.json`.
- Keep placeholder credentials only in [`setup`](setup) and [`wizard.example.json`](wizard.example.json).
