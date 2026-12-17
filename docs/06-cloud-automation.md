# Azure off-site export and backup automation

**Report basis:** Sections 3.11–3.12.

The Azure storage account used StorageV2, Standard LRS, Hot access tier, HTTPS-only, TLS 1.2 minimum and disabled anonymous blob access. The three private containers were `vm-backups`, `application-backups` and `pbs-datastore`; the final design exports the PBS datastore to the last container. Live account and principal identifiers are omitted.

A dedicated service principal used a custom uploader role allowing blob read/write but not delete. A deletion test was denied. This is not immutability: permitted writes may still modify objects. Azure immutable storage was not implemented.

The cloud script verifies the external mount, locks execution, places the datastore in maintenance mode, waits for operations, exports a TAR archive with ACLs/xattrs, encrypts using age, checksums it and resumes normal datastore service before AzCopy upload. The documented local archive was approximately 20 GiB. Full upload was not confirmed; successful 1 MiB test upload and download were demonstrated. See [cloud export excerpt](../scripts/backup/azure-export.md).

## Final schedules (29 November capture)

| Task | Schedule | Mechanism |
| --- | --- | --- |
| VM snapshots | Daily 21:00 | PVE |
| Application backups | Every 4 hours | systemd |
| Cloud export | Daily 23:00 | cron |
| Prune | Daily 21:00 | PBS |
| Verification | Daily 21:30 | PBS |
| Garbage collection | Saturday 18:15 | PBS |

Time zones follow the respective system configurations. Verify job overlap before deploying. Retention: keep-last 6, daily 7, weekly 4, monthly 3. Verification skips previously verified snapshots and rechecks after 30 days. Manual systemd execution succeeded, but uninterrupted scheduled compliance is unproven. See [schedule examples](../configurations/automation/README.md).

![Prune and garbage collection](../screenshots/pbs-prune-gc.png)

![Verification settings](../screenshots/pbs-verification-jobs.png)

The reported successful GC operation reclaimed 3.27 GB in 38 seconds. Low-concurrency AzCopy settings (`AZCOPY_CONCURRENCY_VALUE=1`, `AZCOPY_BUFFER_GB=0.25`) were adopted after network instability. Archive accumulation, USB reliability, scheduling overlap and cloud storage costs remain design concerns.
