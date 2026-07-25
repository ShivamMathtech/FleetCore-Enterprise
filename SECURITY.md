# Security Policy

This repository is a development starter and must be hardened before public deployment.

## Reporting a vulnerability

Do not publish credentials, identity documents, payment data or exploit details in a public issue. Report the affected component, reproduction steps, impact and suggested mitigation through a private security channel maintained by the deploying organisation.

## Required production controls

- Replace all development secrets and demo credentials.
- Use TLS, secure cookies or protected token storage, MFA for privileged users and short-lived access tokens.
- Use PostgreSQL with migrations, encrypted backups and least-privilege database accounts.
- Store KYC and inspection media in encrypted object storage with malware scanning.
- Validate payment webhooks cryptographically and use idempotency keys.
- Apply rate limiting, security headers, dependency scanning, SAST, DAST and container scanning.
- Define retention and access policies for GPS, licence, identity and financial records.
- Restrict refund, write-off, claim and vehicle-retirement actions through maker-checker approval.
