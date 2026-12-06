# Contributing to router-script

Thank you for contributing to `router-script`.

## Workflow

1. Fork the repository and create a feature branch from `master`.
2. Keep [`setup`](setup) and [`wizard.example.json`](wizard.example.json) free of real credentials, MAC addresses, or private IPs.
3. Follow [`.editorconfig`](.editorconfig) formatting rules (UTF-8, LF, 4-space indentation, no trailing whitespace outside `.md`).
4. Verify changes locally before opening a pull request:
   ```bash
   python3 -B -m py_compile wizard.py
   python3 -B wizard.py --defaults -o setup.custom.rsc
   python3 -B wizard.py --config wizard.example.json -o setup.custom.rsc
   ```
5. Open a pull request using the [PR template](.github/PULL_REQUEST_TEMPLATE.md).

## Reporting Issues

See [REPORTING.md](REPORTING.md) for bug report and feature request guidelines. For security issues, see [SECURITY.md](SECURITY.md).
