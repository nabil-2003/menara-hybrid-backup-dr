# Architecture and trust boundaries

The physical host runs Libvirt/KVM. Proxmox VE 9.2.2 and PBS 4.2.0 are separate first-level VMs on that same host. PVE hosts the simulated production systems; PBS owns an external SSD passed through over USB. This creates a separate logical backup plane, not independent physical fault domains.

| Segment | Lab address space | Function |
| --- | --- | --- |
| Libvirt upstream | 192.168.122.0/24 | PVE/PBS connectivity and upstream NAT |
| Internal transit | 192.168.100.0/24 | OPNsense transit |
| Production | 192.168.10.0/24 | AD and application services |
| Employees | 192.168.40.0/24 | Employee workstation |
| Azure VNet | 10.60.0.0/16 | Private cloud infrastructure |
| Azure server subnet | 10.60.2.0/24 | Additional domain controller |
| Azure client subnet | 10.60.3.0/24 | Reserved |
| GatewaySubnet | 10.60.255.0/27 | Azure VPN gateway |

Backup and management interfaces were configured, but their complete addressing and VLAN IDs were not retained. No complete final firewall export is available. These are private simulation addresses, not production details.

| VM | Function | Lab address |
| --- | --- | --- |
| 100 | Linux employee client | 192.168.40.10 |
| 101 | OPNsense firewall/router | multiple interfaces |
| 102 | DC-MENARA: AD DS/DNS | 192.168.10.10 |
| 103 | menaraserver: ERP, Shop, Samba | 192.168.10.11 |
| Azure DC02 | Additional AD DS/DNS | 10.60.2.20 |
| PBS | Local backup server | 192.168.122.163 |

## Primary flows

- PVE and Linux backup client → PBS: TLS, TCP 8007, dedicated backup identities.
- App backend → DC: LDAPS TCP 636, certificate validation; domain services require additional DNS/Kerberos/RPC/SMB flows.
- Clients → applications: HTTPS TCP 8443; Samba TCP 445 where authorized.
- OPNsense ↔ Azure gateway: site-to-site IKEv2/IPsec; peer IPs and PSK omitted.
- Provisioning agent → Entra: outbound HTTPS.
- PBS → Azure Blob: HTTPS/AzCopy for encrypted archive export.

![Recovery paths design](../architecture/disaster-recovery-paths.jpg)

This is a conceptual illustration; the complete Azure-to-PBS recovery path has not been validated. Local backups and AD replication have distinct objectives: a replicated directory is not a backup, and the shared host is not a high-availability cluster.
