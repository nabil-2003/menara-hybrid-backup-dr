# Active Directory, Microsoft Entra and TLS

**Report basis:** Sections 3.3, 3.5 and 3.7.

DC-MENARA was deployed with Windows Server AD DS/DNS for `menara.local`; MENARA-DC02 in Azure joined the same forest as an additional writable domain controller with DNS and Global Catalog. AD security groups cover IT_ADMIN, DEVELOPER, COMMERCIAL, PRODUCTION, LOGISTICS, FINANCE, MANAGEMENT and EMPLOYEE (`GG_MENARA_` prefix).

Diagnostic commands:

```powershell
Resolve-DnsName -Type SRV _ldap._tcp.dc._msdcs.menara.local
repadmin /replsummary
repadmin /showrepl
dcdiag /test:dns /s:DC-MENARA
```

The recorded replication error was 8524 (DNS lookup failure). DNS records, including the remote controller's GUID CNAME, were inspected, followed by topology/synchronization refresh:

```powershell
repadmin /kcc
repadmin /syncall DC-MENARA /Ade
repadmin /syncall MENARA-DC02 /Ade
```

Earlier replication results showed 0/5 failures for both controllers; those results are not a final post-rebuild health check. The report also records passing DNS/connectivity diagnostics.

### Original diagnostic excerpt (25 November 2026)

Selected exact lines from the supplied AD diagnostics transcript; surrounding device IDs, GUIDs, and unrelated fields are omitted. Successful partition attempts coexisted with a recorded DNS failure, so this is not a clean final replication summary.

```text
Last attempt @ 2026-11-25 12:35:52 was successful.
Last attempt @ 2026-11-25 12:37:06 was successful.
******* 1 CONSECUTIVE FAILURES since 2026-11-25 11:55:51
Last error: 8524 (0x214c):
The DSA operation is unable to proceed because of a DNS lookup failure.
DC-MENARA passed test Connectivity
DC-MENARA passed test DNS
menara.local passed test DNS
```

![Security groups](../screenshots/ad-security-groups.png)

## Entra Cloud Sync

After rebuilding the local forest, the provisioning agent was reinstalled. A dedicated cloud administrator was assigned Hybrid Identity Administrator; the provisioning agent used `provAgentgMSA`. AD-to-Entra synchronization and password hash synchronization were configured. Initial quarantine cleared and a Healthy configuration was observed. Independent cloud sign-in and post-recovery synchronization were not validated.

![Healthy Cloud Sync configuration](../screenshots/entra-cloud-sync-healthy.png)

![Cloud Sync conceptual illustration](../architecture/entra-cloud-sync.jpg)

The design illustration depicts the identity flow; device synchronization was not demonstrated.

## Application TLS and LDAPS

The ERP backend uses LDAPS on TCP 636 with a configured trusted DC certificate. ERP and Shop use Nginx TLS on TCP 8443 with separate web certificates. A complete two-tier enterprise CA and LDAPS failover were not validated.

```bash
openssl s_client -connect dc-menara.menara.local:636 \
  -servername dc-menara.menara.local -verify_return_error \
  -CAfile certs/dc-menara.crt </dev/null
```

The inspection example requires a valid lab trust certificate. Never disable TLS validation to reproduce a successful result. Keep private keys and certificate trust material protected during recovery.
