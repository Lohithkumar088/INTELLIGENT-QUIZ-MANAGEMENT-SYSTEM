# Security policy

## Supported code

Security fixes should target the current `main` branch. No published release support window is defined.

## Reporting a vulnerability

Do not open a public issue containing credentials, personal data, or an exploitable proof of concept. Contact the repository maintainer privately through a channel they control and include the affected component, impact, and safe reproduction steps. This repository does not currently publish a dedicated security contact address.

## Credential and deployment guidance

- Use `.env` or the hosting platform's secret store for credentials; never commit real values.
- Rotate credentials that have appeared in source or Git history.
- Set `DEBUG=False`, a strong `SECRET_KEY`, exact host/origin allowlists, HTTPS, and production email/storage settings before external use.
- Back up the database and user-uploaded media before operational changes.

See [security configuration](docs/security/SECURITY_CONFIGURATION.md) and the [security audit](docs/security/SECURITY_AUDIT.md).
