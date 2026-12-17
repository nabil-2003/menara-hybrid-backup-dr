# menara-azure-backup.sh — documented operations

Location: `/usr/local/sbin/menara-azure-backup.sh` on PBS. Report sections 3.11–3.12. Original full script not included.

After mount verification, locking, offline maintenance and waiting for datastore tasks, the core operations are represented by the following condensed report excerpt:

```bash
tar --numeric-owner --acls --xattrs \
  -C /mnt/external -cf - backup | \
  age -R /etc/menara-azure/azure-backup.pub -o "$FILE.partial"
mv "$FILE.partial" "$FILE"
sha256sum "$FILE" > "$FILE.sha256"
# Return the datastore to normal operation before transferring.
azcopy copy "$FILE" "$AZURE_DESTINATION/" --overwrite=false
azcopy copy "$FILE.sha256" "$AZURE_DESTINATION/" --overwrite=false
```

This is **not a runnable safe backup script**. It omits prerequisite checks, protected authentication, pipeline error propagation, maintenance cleanup and other control flow. Archive generation (~20 GiB) succeeded locally. Complete cloud archive upload was not confirmed. AzCopy small-object testing succeeded after reducing concurrency. Keep the age private key outside the export and maintain a separately secured recovery copy.
