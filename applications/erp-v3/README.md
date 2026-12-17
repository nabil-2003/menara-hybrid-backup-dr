# ERP V3 — recovered laboratory application source

This source was recovered from the supplied `menara-erp-v3.zip` dated 25 November 2026. It is the historical **in-place V2-to-V3 upgrade** source, not a standalone reproduction of the final infrastructure. The app source, Compose and Nginx are retained; a lab-specific LDAP certificate fingerprint in `upgrade.sh` was replaced with the required environment variable `EXPECTED_LDAP_CERT_SHA1` (validated as 40 uppercase hex characters, no colons), and one example test username was generalized. Obtain the expected fingerprint from a trusted independent source, not from an unverified server connection. No secrets, existing database, live certificates or full V2 installation are provided. The code has not been re-deployed for this package.

Do not run the upgrade on a live installation without testing, secure backups, review and a rollback plan. The following historical deployment notes explain its original prerequisites and constraints.

---

# MENARA ERP V3 — lab upgrade

An in-place upgrade for the working `menara-erp-v2` Compose project. This is not a fresh installation. It retains the existing `.env`, PostgreSQL volume `menara-erp-v2_erp_data`, ERP TLS certificate and DC01 LDAPS certificate. The old `menara-services` stack is not modified. The existing Python authentication, session and role-check functions are unchanged.

## Deploy

1. Extract the ZIP into a separate `~/menara-erp-v3` directory on menaraserver. Do not extract over `~/menara-erp`.
2. Review `nginx.conf`. The ERP is currently allowed only from 192.168.10.0/24; add other trusted employee subnets only if required. Do not allow the entire internet. Docker NAT and upstream proxies may affect the observed client address; verify from permitted and prohibited clients. Nginx uses the actual peer address, not arbitrary forwarded headers.
3. Run `bash ~/menara-erp-v3/upgrade.sh`. The script stops the V2 web/API services briefly, archives the V2 files, creates a PostgreSQL custom dump and checks its archive listing, then upgrades the same project. The backup includes database credentials and TLS private keys: protect it, copy it to protected backup storage and perform a restore test. The dump listing is not a full restore test. No `down -v` is used. On failure the script attempts application rollback, not database rollback; additive schema changes remain.
4. On DC01 add a DNS A record `shop.menara.local` pointing to 192.168.10.11 (if absent); preserve the existing ERP record. Both sites use port 8443 to avoid disrupting other services. `.local` is a lab hostname, not public internet DNS. Do not expose either site to the internet in this simulation.
5. Employee URL: https://erp.menara.local:8443. The ERP certificate is retained. Customer URL: https://shop.menara.local:8443. Verify the new shop certificate SHA-256 fingerprint via a trusted channel and configure a site-specific browser exception if needed. No full PKI is installed.

## Test in order

- Verify `docker compose -p menara-erp-v2 ps` in `~/menara-erp` and `docker compose -p menara-erp-v2 logs --tail=40 api nginx`.
- Open ERP; log in with an authorized synthetic AD test user (short AD username), verify role. Sign out. Repeat for other accounts.
- Open shop; add two different products to cart, submit, save private tracking reference, track status. Each item creates a separate workflow order line under one checkout reference, within a single database transaction.
- Commercial confirms or rejects each pending line. Production starts and completes each confirmed line. Completion increases stock; shipment atomically decreases stock. Logistics can adjust inventory with a reason, ship and deliver. Finance invoices delivered lines and records simulated full payments with a reference; this closes the order. Management sees database-driven KPIs. IT views login history, session roles, revocation, audit and health. Management can assign tasks and publish announcements; employees can complete their own tasks. Developer can check API/database health.
- Verify the public host denies `/api/auth/me`, `/api/orders`, `/api/admin/audit`, `/erp.js` and other internal paths. Verify ERP denies traffic from a non-allowed network. Verify unauthenticated internal endpoints return 401 and wrong roles return 403; test invalid order transitions return 409. Confirm existing orders and invoices still exist.
- Tracking references are random bearer secrets; keep private. Public tracking omits customer identity and payment amounts. Payments are simulated, not connected to payment providers.

## Limitations

The UI is lightweight vanilla HTML/CSS/JS with stylized catalogue illustrations; not a full commercial ERP. IT users list is ERP login history, not full LDAP directory management. Existing V2 paid invoices lack payment references/timestamps and older orders lack tracking references; they are retained. Existing stock has no historical movement reconstruction. No partial payments, quotations, multi-warehouse accounting, or physical DMZ isolation. Existing session roles are cached for up to one hour; administrators can revoke sessions. DC02 LDAPS failover and full PKI are postponed. Logical host separation is not a replacement for OPNsense segmentation. Source syntax checks only; Docker, PostgreSQL migrations, Nginx and live LDAP need on-site validation.

## Manual rollback

If needed, stop API and nginx from the existing project, restore the saved application archive to `~/menara-erp`, then run `docker compose -p menara-erp-v2 up -d --build api nginx`. Additive database columns/tables can remain; V3 business records may not be fully represented in V2. Restore the database dump only through a separate planned recovery procedure, since restoring it over live data would discard post-backup changes.
