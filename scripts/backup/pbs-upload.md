# menara-backup-auto.sh — documented operations

Location: `/usr/local/sbin/menara-backup-auto.sh`. Report sections 3.10 and 3.12. Original full script not included.

Generate the backup set, load protected repository credentials and encryption password, upload to PBS with client-side encryption and clean staging only after success. The report provides this command pattern:

```bash
proxmox-backup-client backup \
  services.pxar:"$BACKUP_DIR" \
  --repository "$PBS_REPOSITORY" \
  --backup-id menaraserver \
  --keyfile /etc/menara-backup/encryption-key.json
```

The variables and key must be provided by the authorized local configuration. No encryption key or token is included. The group was `host/menaraserver`. The report records successful manual invocation of the systemd service and encrypted snapshots.
