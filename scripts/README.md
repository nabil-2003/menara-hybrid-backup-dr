# Backup and recovery script documentation

The report describes five custom scripts, but the **full original shell source was not supplied**. The Markdown files here preserve the documented operations, invocation examples and selected code patterns. They intentionally have no executable `.sh` extension and are not working replacements. The original implementation would need to be retrieved from the lab before operational deployment. No generated code is passed off as the tested historical implementation.

| Documented original | Reference |
| --- | --- |
| `menara-backup.sh` | [Application backup](backup/application-backup.md) |
| `menara-backup-auto.sh` | [Encrypted PBS upload](backup/pbs-upload.md) |
| `menara-azure-backup.sh` | [Encrypted cloud export](backup/azure-export.md) |
| `menara-recover.sh` | [Selective recovery](recovery/selective-db.md) |
| `menara-azure-restore.sh` | [Cloud recovery](recovery/azure-restore.md) |
