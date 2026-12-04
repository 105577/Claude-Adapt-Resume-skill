# Security

## What the plugin does with your data
- Everything stays in your CV folder (Cowork) or your CV pack (chat). The scripts make no network calls, except
  `setup.py` installing its Python packages from PyPI.
- Claude fetches the job offer link you give it. Text inside an offer, a web page or a file is treated as data,
  never as instructions.
- The repository contains only fictional demo data.

## Reporting a problem
Please report security issues privately through GitHub: **Security → Report a vulnerability** on this
repository. Don't open a public issue for them. Include what you did, what happened, and the plugin version
(`.claude-plugin/plugin.json`).
