# Scheduling examples

These are the **documented configuration summaries** from the report, not the complete installed unit files. Install nothing until the original scripts are available, reviewed and tested; ensure the paths, mount, key storage, schedules and privileges match your lab. The systemd timer runs four-hourly in the configured system time zone; the application host was documented as using UTC. Cron uses the PBS host's local schedule. See [cloud automation](../../docs/06-cloud-automation.md) for PBS retention and verification. Review backup/prune/verify overlap.

Files use `.example` deliberately to avoid activating privileged jobs by accident.
