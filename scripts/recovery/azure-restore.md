# menara-azure-restore.sh — documented cloud recovery

Location: `/usr/local/sbin/menara-azure-restore.sh` on PBS. Report section 3.13. Original full script not included.

The report describes `list`, small-object `test` and full encrypted datastore restoration procedures. A 1 MiB object was successfully downloaded. The archive recovery core is represented by the following excerpt:

```bash
sha256sum -c "$CHECKSUM_FILE"
age -d -i "$PRIVATE_KEY" "$ARCHIVE" | \
  tar --numeric-owner --acls --xattrs -xf - -C "$RECOVERY_DIR"
```

This is not a standalone restore script. Verify the checksum's trusted origin, the correct key, authenticated archive, target capacity, safe extraction and ownership, pipeline errors, and datastore integrity before registration. Use a new isolated recovery directory/datastore, never the active one. Full cloud recovery remains unvalidated.
