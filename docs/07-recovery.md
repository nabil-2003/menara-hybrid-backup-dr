# Disaster recovery runbook

**Report basis:** Sections 3.13–3.14. The following is a documented workflow, not an automated installer. Test only on isolated systems. Recovery is a privileged, potentially destructive operation.

## Preflight

Identify the incident and required recovery granularity. Verify the selected snapshot, storage availability, target capacity, backup age, and encryption key availability. Preserve the current system and confirm a rollback plan. Isolate restored machines from the operational network, especially domain controllers and machines sharing IP addresses.

## VM recovery (local PBS)

In Proxmox VE, select `menara-pbs`, choose a verified snapshot, restore to an unused VM ID and suitable target storage, then inspect its configuration before boot. Restore to a test network first. Never connect two copies of the same DC or application VM to the same live network without a safe identity/recovery plan.

| Experiment | Original → test VM | Recorded observation |
| --- | --- | --- |
| Firewall | 101 → 201 | Restored and booted; time not recorded |
| Linux | 103 → 104 | 242.44 s disk restoration, boot and four containers visible |
| Windows | 102 → 104 (separate test) | 707.2 s restore task; boot and directory objects accessible |

![Windows restoration task](../screenshots/windows-restore-task.png)

![Restored directory objects](../screenshots/windows-restored-ad.png)

## Selective database recovery

The documented `menara-recover.sh db` restored the selected encrypted PBS application snapshot, checked all 13 files, restored PostgreSQL to a temporary database, stopped dependent services, preserved the original database, switched database names, restarted the services and logged recovery/rollback information. The preserved database provides a potential rollback path; successful rollback was not independently demonstrated.

See [selective recovery excerpt and reported outcome](../scripts/recovery/selective-db.md). The 4-second measurement is the script duration, not end-user service RTO. A table list is not proof of all business records or transaction consistency; validate application functions and data before resuming use.

## Off-site recovery

The documented `menara-azure-restore.sh` lists objects, downloads test objects and is designed to retrieve an archive plus checksum, validate, decrypt with the separately held age key and extract into a new directory. Register a recovered PBS datastore separately after checking its structure, ownership and verification. Never overwrite the active datastore. Encrypted application backups may additionally require their PBS client-side key.

See [cloud recovery excerpt](../scripts/recovery/azure-restore.md). The small-object download was tested; the full cloud datastore restoration was not. Do not present it as a proven disaster recovery route.
