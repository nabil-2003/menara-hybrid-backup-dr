# menara-recover.sh — documented selective database recovery

Location: `/usr/local/sbin/menara-recover.sh`. Report section 3.13. Original full script and raw terminal log not bundled.

The recorded invocation was:

```bash
sudo menara-recover.sh db
```

The recovery retrieved/decrypted a PBS snapshot, verified all files, restored PostgreSQL into a temporary database, stopped dependent containers, preserved the existing database, switched database names, restarted services and retained rollback information. Do not run these steps against a live database without a reviewed script, isolated test and recovery plan.

Report transcription (selected lines; not a newly generated or independently verified raw log):

```text
Snapshot: host/menaraserver/2026-11-27T15:28:43Z
restore complete (109.523 KiB processed in <0.1s)
./postgresql/erp.dump: OK
./postgresql/globals.sql: OK
./erp/menara-erp-v3.tar.gz: OK
./samba/shared.tar.gz: OK
Production database replaced.
Previous database preserved:
erp_before_20261127_153926
Duration: 4 seconds
```

All thirteen file checks passed; nine tables were listed; PostgreSQL was healthy and API/Nginx were restarted according to the report. This is a script-duration measurement, not complete service RTO. Rollback preservation is not a tested rollback result.
