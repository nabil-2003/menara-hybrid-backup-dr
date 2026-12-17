# Enterprise application layer

**Report basis:** Sections 3.6–3.7; supplied `menara-erp-v3.zip`.

The Linux VM hosts a simulated ERP and customer Shop. Nginx serves static frontends and proxies the FastAPI backend. PostgreSQL 17 stores business data in a named volume. The app uses LDAPS authentication, AD group-derived roles, server-side session state, parameterized SQL, CSRF origin/header checks and restricted Nginx routes. Samba is installed on the host and pgAdmin is a separate administration service.

```mermaid
flowchart LR
  E[Employee] -->|HTTPS 8443| N[Nginx ERP / Shop virtual hosts]
  C[Customer - lab] -->|HTTPS 8443| N
  N -->|Static files| UI[HTML CSS JS]
  N -->|API| A[FastAPI]
  A -->|SQL| DB[(PostgreSQL 17)]
  A -->|LDAPS 636| AD[Active Directory]
  E -->|SMB| S[Samba shared directory]
```

The recovered V3 source is [here](../applications/erp-v3/). It includes the API, database schema initialization, frontends, Compose, Nginx and historical V2-to-V3 upgrade helper. The report describes the final V3 project; the recovered archive itself upgrades the **existing V2 Compose project and volume**. These are different deployment contexts. Do not use the upgrade helper as a fresh-install script or infer a final production configuration from it.

## Application roles and workflow

Commercial confirms/rejects orders; Production advances manufacturing; Logistics manages stock and shipment; Finance handles simulated invoices/payments; Management sees KPIs/tasks; IT sees audit/session functions; Developer checks health; Employee handles assigned work. Payments are simulated and there is no payment-provider integration.

The nine recorded PostgreSQL tables are `announcements`, `attempts`, `audit`, `invoices`, `orders`, `products`, `sessions`, `stock_movements`, `tasks`.

## Samba

The selected domain configuration is recorded in [smb.conf excerpt](../configurations/samba/smb.conf.example). The share root is `/srv/menara/shared`. Domain users are authorized through AD; the full effective Samba file and machine-account state are not included. Inspection:

```bash
sudo testparm -s
wbinfo -t
wbinfo -u
wbinfo -g
```

The source bundle does not include database contents, AD credentials, keytabs, certificates or live application data. The source was syntax-checked for packaging, not re-deployed or tested against a live directory.
