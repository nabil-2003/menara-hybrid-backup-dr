# menara-backup.sh — documented operations

Location: `/usr/local/sbin/menara-backup.sh` on the Linux app server. Report sections 3.10 and 3.13. Original full script not included.

The documented operations are lock acquisition, temporary staging, logical PostgreSQL export (custom format and globals), archive of ERP project, Samba share/config with ACLs and xattrs, Docker metadata, pgAdmin data, integrity manifest and atomic publication.

The following is the representative command listing from the report, deliberately incomplete:

```bash
pg_dump -Fc
pg_dumpall --globals-only
tar --acls --xattrs
docker inspect
docker volume inspect
docker network inspect
sha256sum
```

These need real arguments, a verified consistent backup context, correct database/container identity and secure error handling; do not execute as a script. For the completed set, integrity verification used `sha256sum -c SHA256SUMS` from the backup directory. The original invocation was `sudo /usr/local/sbin/menara-backup.sh`.
