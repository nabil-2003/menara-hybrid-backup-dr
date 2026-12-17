# Proxmox Backup Server and application protection

**Report basis:** Sections 3.8–3.10.

PBS 4.2.0 owns an external Samsung 250 GB SSD mounted at `/mnt/external` (ext4). Datastore `menara-bak` uses `/mnt/external/backup`; PVE registers it as `menara-pbs` with TLS fingerprint verification and a dedicated API token. Application backups use a separate token. Both use the restricted DatastoreBackup role. No token values or encryption keys are included.

## VM snapshots

The equivalent CLI procedure (review the VM IDs and storage before running):

```bash
vzdump 101 102 103 --storage menara-pbs --mode snapshot
```

| VM | System | Logical disk size | Verified in final inventory |
| --- | --- | --- | --- |
| 101 | OPNsense | 32 GiB | Yes |
| 102 | Windows AD | 60 GiB | Yes |
| 103 | Linux app | 32 GiB | Yes |

The captured VM snapshots are not client-side encrypted. Separate AD system-state and firewall XML recovery were not demonstrated.

![Backup inventory](../screenshots/pbs-backup-inventory.png)

![Snapshot details and verification flags](../screenshots/pbs-snapshot-details.png)

## Application protection

The documented `menara-backup.sh` uses locking, a staging directory and publication of a completed set; PostgreSQL custom dumps and globals, TAR archives (including Samba ACLs/xattrs), Docker metadata, ERP files, pgAdmin data and a SHA-256 manifest. `menara-backup-auto.sh` transfers the completed set through `proxmox-backup-client` with a client-side encryption key. Local staging is cleaned after a successful transfer according to the documented workflow.

See [application backup excerpts](../scripts/backup/application-backup.md) and [encrypted PBS upload](../scripts/backup/pbs-upload.md).

```text
docker/{containers.json,images.txt,networks.txt,volumes.json}
erp/menara-erp-v3.tar.gz
pgadmin/data.tar.gz
postgresql/{contents.txt,erp.dump,globals.sql}
samba/{config.tar.gz,krb5.keytab,shared.tar.gz,smb-effective.conf}
SHA256SUMS
```

The archive contains sensitive data in the real lab, including configuration and keytab; none of those backup payloads are committed here. The repository stores documentation only. The full original scripts were not bundled, so the excerpts are not executable replacements. The dump is application-level protection, not a claim of an atomic snapshot across every service.

![PBS conceptual deduplication](../architecture/pbs-deduplication.jpg)

The chunk sizes and snapshot labels in this generated illustration are explanatory examples, not laboratory measurements.
