# PBS configuration reference

Datastore: `menara-bak`; path: `/mnt/external/backup`; storage ID in PVE: `menara-pbs`. PBS server in the lab: `192.168.122.163:8007`. Dedicated tokens with DatastoreBackup permission and TLS fingerprint verification. Use a locally verified fingerprint, never a value copied from an unrelated deployment.

Example mount entry (replace UUID with the correct locally verified external filesystem UUID):

```fstab
UUID=<EXTERNAL_SSD_UUID> /mnt/external ext4 defaults,nofail,x-systemd.device-timeout=10s 0 2
```

Validate the mount before creating or writing a datastore. A missing disk could otherwise cause writes to the root filesystem. The report documents recurring USB disconnections; this is not an offline/air-gapped storage implementation.
