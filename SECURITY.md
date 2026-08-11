# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.0.x   | Yes       |

## Reporting a Vulnerability

If you discover a security issue, **do not** open a public GitHub issue.

Please report it privately to the repository owner via GitHub Security Advisories or direct message.

## Security Notes

This project is an **educational / demo** API. Before production use:

- Add authentication and authorization (API keys, JWT, OAuth).
- Move password storage from flat files into a secured database.
- Use HTTPS (reverse proxy with TLS).
- Do not expose ports directly to the internet without a firewall.
- Never commit `.env`, `users.db`, `passwords.txt`, or Docker Hub tokens.

## What Must Not Be Committed

- `.env` files with secrets
- `users.db` — contains user data
- `passwords.txt` — contains password hashes
- Docker credentials or personal access tokens

All of the above are listed in `.gitignore`.
