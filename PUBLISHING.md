# Publishing the repository

1. Keep the original LaTeX report private and separate. Review this portfolio package with your supervisor/organization before public release.
2. Extract this ZIP and enter its `menara-hybrid-backup-dr` directory. Run `python3 tools/check_repository.py` and inspect the source and screenshots.
3. From the extracted project directory, initialize and review the local Git repository:

```bash
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "Document hybrid backup and disaster recovery lab"
```

4. With GitHub CLI authenticated, create and push a new private repository:

```bash
gh repo create menara-hybrid-backup-dr --private --source=. --remote=origin --push
```

If you already created an empty repository on GitHub, use `git remote add origin <YOUR_REPOSITORY_URL>` and `git push -u origin main` instead of the creation command. Alternatively, upload the extracted files through the GitHub web interface, preserving directories (do not upload just the ZIP). Verify README images and links on GitHub. Only switch visibility to public once authorized and after reviewing the staged contents.

Suggested description: `Hybrid enterprise infrastructure lab: Azure IPsec, AD/Entra, Proxmox backups, encrypted cloud export and selective disaster recovery.`

Suggested topics: `cybersecurity`, `disaster-recovery`, `backup`, `proxmox`, `azure`, `active-directory`, `docker`, `postgresql`, `infrastructure`, `homelab`.

No open-source license has been added because publication/reuse permission has not been established.
