# Experimental results and evaluation

Source: the supplied illustrated report, sections 3.9, 3.12–3.15, and the original captures retained in [screenshots](../screenshots/). The report explicitly notes that some original terminal logs and complete scripts were not bundled. Results below are not newly measured.

| Evidence / metric | Result | Evidence level |
| --- | --- | --- |
| PostgreSQL selective recovery | 4 s; 13/13 checks; nine tables; previous DB preserved | Reported terminal extract; original raw log not bundled |
| Linux disk restoration | 242.44 s, 135.16 MB/s reported | Reported task metrics; boot and running containers supported by original screenshot |
| Windows VM restoration | 11 min 47.2 s (707.2 s), task OK | Original task screenshot |
| Windows directory inspection | AD objects visible after boot | Original screenshot; post-restore AD replication and Entra sync not proven |
| OPNsense restoration | Successful boot, time not recorded | Reported experiment |
| Cloud transfer | 1 MiB test upload and download | Reported transfer; full archive recovery untested |
| PBS utilization | 39.70 GB / 244.96 GB (16.21%) | Original datastore summary screenshot |
| PBS deduplication | 7.57× | Original datastore summary, last GC statistic |
| Backup verification | 3/3 VM; 2/5 application at capture | Original inventory screenshot |
| GC | 3.27 GB removed; 38 s; status OK | Original maintenance screenshot |

![Linux recovery console](../screenshots/linux-vm-recovery.png)

The restored Linux console shows the earlier application snapshot, not necessarily final ERP V3.

## Recovery objectives

| Objective | Target | Evaluation |
| --- | --- | --- |
| Application RPO | 4 h | Timer configured; continuous compliance not demonstrated |
| VM RPO | 24 h | Daily schedule configured; continuous compliance not demonstrated |
| Service RTO | 2 h | Recorded restoration operations were below target; end-to-end service RTO unmeasured |
| Off-site recovery | Recoverable cloud copy | Small-file transfer only; complete restore untested |

The selected database snapshot (15:28:43 UTC) was 10 min 43 s old at recovery start (15:39:26 UTC), on 27 November 2026. Snapshot age is not a measurement of lost transactions.

## Limitations and next steps

- Separate production and backup hardware; resolve repeated USB storage disconnects.
- Validate an independent off-site backup end to end, add immutability and controlled archive cleanup.
- Add VM client-side encryption and documented separate key recovery; test AD system-state and firewall configuration recovery.
- Validate directory replication and Entra sign-in after recovery; measure actual end-user RTO and RPO under realistic workload.
- Add centralized monitoring, alerting and unattended schedule validation.

This simulation does not establish production high availability or a fully validated 3-2-1-1-0 policy.
