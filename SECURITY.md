# Security and publication review

This is a historical simulation-only portfolio, not a hardened production distribution. Keep the repository private until the author has the necessary permissions. No license is asserted. The source archive includes older dependency versions; review security advisories and upgrade/test before deployment.

## Before publishing

- Verify all screenshots and documents are approved for disclosure. Public peer IPs, tenant/account identifiers, real user information and unredacted authentication screens must stay private.
- Never commit `.env`, credentials, passwords, API tokens, VPN PSKs, keytabs, private keys, certificate bundles, backup archives, databases, raw logs or firewall exports. Review staged files, not just `.gitignore`.
- Rotate any credentials previously exposed during lab work; deletion from a working tree does not erase Git history.
- Do not expose the historical ERP/Shop publicly or run privileged backup/recovery commands on production. Preserve current data and validate recovery on isolated systems.

The package deliberately omits the full academic report and raw unrestricted evidence. Private RFC1918 addresses and synthetic domain/service names remain as lab context. Redactions and source scanning are best-effort; they do not replace an authorization and security review.

Report vulnerabilities privately to the repository owner, not in a public issue containing credentials or exploitable internal details.
