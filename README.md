# MENARA | Hybrid Backup & Disaster Recovery

**Cybersecurity and cloud infrastructure engineering — internship laboratory**

A simulation of a hybrid enterprise environment integrating on-premises virtualization, segmented networking, Microsoft Azure, centralized identity, containerized business applications and automated backup and recovery. The laboratory uses synthetic data; it is not a deployment of MENARA Préfa's production infrastructure.

`Proxmox VE` · `Proxmox Backup Server` · `OPNsense` · `Azure` · `Active Directory` · `Entra ID` · `Docker` · `FastAPI` · `PostgreSQL` · `Nginx` · `Samba` · `Bash` · `PowerShell`

## Project objective

Design an infrastructure that can protect virtual machines and application data, recover selected services without restoring an entire server, and provide a path to encrypted off-site backup. The work covers architecture, implementation, troubleshooting, scheduling and measured recovery experiments.

## Architecture

```mermaid
flowchart LR
    subgraph Lab[On-premises simulation - shared physical host]
      direction TB
      subgraph PVE[Proxmox VE - nested]
        FW[OPNsense - VM 101]
        DC[Windows AD DS and DNS - VM 102]
        APP[Linux ERP / Shop / Samba - VM 103]
        PC[Employee workstation - VM 100]
        PC --> FW
        FW --> DC
        FW --> APP
      end
      PBS[Proxmox Backup Server - separate VM]
      SSD[(External SSD datastore)]
      PVE -->|VM backups| PBS
      APP -->|Encrypted application backups| PBS
      PBS --> SSD
    end
    subgraph Cloud[Microsoft Azure and Entra]
      GW[Azure VPN Gateway]
      DC2[Private Azure domain controller]
      ENTRA[Microsoft Entra ID]
      BLOB[(Azure Blob Storage)]
      GW --> DC2
    end
    FW <-->|Site-to-site IPsec / IKEv2| GW
    DC <-.->|AD replication over VPN| DC2
    DC -->|Cloud Sync agent / HTTPS| ENTRA
    PBS -.->|Encrypted datastore archive - full upload not confirmed| BLOB
```

The local PBS recovery path was tested. The dashed cloud backup path represents the implemented export workflow, with small-object transfer demonstrated but full archive recovery not validated. See [architecture and boundaries](docs/01-architecture.md).

## What was implemented

| Area | Implementation |
| --- | --- |
| Infrastructure | Nested Proxmox VE; separate PBS VM; external SSD; four enterprise VMs |
| Network security | OPNsense segmentation, firewall rules, NAT, Azure site-to-site IPsec and forced-tunneling experiment |
| Hybrid identity | AD DS and DNS, second domain controller in Azure, Microsoft Entra Cloud Sync |
| Business applications | ERP and Shop, FastAPI, PostgreSQL 17, Nginx TLS, LDAPS and Samba |
| Backup | PBS VM snapshots, encrypted application archives, SHA-256 integrity checks, retention and verification |
| Off-site protection | Azure Blob Storage, restricted service principal, encrypted datastore export with age and AzCopy |
| Recovery | VM restoration; selective PostgreSQL replacement preserving the previous database; cloud small-file download |

## Recorded results

| Experiment / metric | Observed result |
| --- | --- |
| Selective PostgreSQL recovery | **4 s** script execution; 13/13 file checks passed; nine tables recovered; previous database retained |
| Linux disk restoration | **242.44 s** (about 4 min 02 s); boot and running containers observed |
| Windows VM restoration | **707.2 s** (11 min 47.2 s); restore task OK; directory objects accessible |
| OPNsense restoration | Successful boot reported; duration not recorded |
| PBS deduplication factor | **7.57×** (29 November 2026 datastore summary) |
| VM snapshots | 3/3 verified; no client-side encryption |
| Application snapshots | 5 encrypted snapshots; 2/5 verified at capture time |
| Cloud transfer | 1 MiB test upload and download succeeded; complete ~20 GiB archive upload not confirmed |

These are laboratory measurements, not production benchmarks or end-to-end service RTO measurements. [Evidence and evaluation](docs/08-results.md) identifies the source and limitations of each result.

### Backup storage evidence

![PBS datastore statistics, cropped from the original laboratory screenshot](screenshots/pbs-datastore-summary.png)

*Observed datastore summary: 39.70 GB used of 244.96 GB, 16.21% utilization and 7.57 deduplication factor.*

### Selective recovery design

![Conceptual selective recovery workflow](architecture/selective-recovery-workflow.jpg)

*Design illustration, not a test transcript. Only the PostgreSQL selective recovery mode is documented as tested.*

## Repository guide

| Path | Contents |
| --- | --- |
| [`docs/`](docs/) | Technical implementation, command procedures, recovery runbook and results |
| [`architecture/`](architecture/) | Selected original generated illustrations and architecture notes |
| [`screenshots/`](screenshots/) | Cropped/redacted original implementation evidence and provenance index |
| [`applications/erp-v3/`](applications/erp-v3/) | Recovered ERP/Shop source archive, with publication-oriented sanitization |
| [`configurations/`](configurations/) | Documented configuration fragments and scheduling examples |
| [`scripts/`](scripts/) | Documented excerpts from five backup/recovery scripts; **not full executable originals** |
| [`tools/`](tools/) | Local repository checks (no infrastructure deployment) |

## Documentation

1. [Architecture and network boundaries](docs/01-architecture.md)
2. [Virtualization, networking and Azure](docs/02-infrastructure.md)
3. [Hybrid identity and certificates](docs/03-identity.md)
4. [Enterprise applications](docs/04-applications.md)
5. [PBS and application backups](docs/05-backup.md)
6. [Cloud export and scheduling](docs/06-cloud-automation.md)
7. [Disaster recovery runbook](docs/07-recovery.md)
8. [Measured results and limitations](docs/08-results.md)

## Start here

This repository is an engineering portfolio and documented lab, not a one-command installer. Read the architecture and runbooks before attempting a reproduction. The application archive is an in-place V3 upgrade for an earlier V2 environment, with external AD, certificates and a PostgreSQL volume as prerequisites. See its [source guide](applications/erp-v3/README.md). The backup/recovery shell excerpts are deliberately non-executable documentation; the original full scripts were not included in the report archive.

## Security and publication

No production data, live credentials, TLS private keys, VPN PSK, real public peer addresses or tenant identifiers are intentionally included. Lab names and private address ranges are retained where necessary to explain the simulation. The original academic report and unrestricted raw evidence remain separate. Review [SECURITY.md](SECURITY.md) and obtain the required company/university permission before changing the repository from private to public. No open-source license is asserted without authorization.

**Author:** Nabil Filali · Internship engineering project, 2026.
