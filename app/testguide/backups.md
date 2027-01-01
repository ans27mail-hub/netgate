---
title: Backups
feature: backups
order: 76
---
1. Settings → Backups: make a backup now. => A new backup appears in the list with its size.
2. Download it. => A file downloads.
3. (v1.1) On the NetGate in its own container: Settings → Backups. => The page shows **Upload a Backup**.
4. (v1.1) Upload a backup file downloaded from the old NetGate. => "Uploaded as netgate-uploaded-….dump" and the file is in the list.
5. (v1.1) Try to upload a file that is not a backup (for example a picture). => "That is not a NetGate backup file" and nothing is added.
6. (v1.1) On the container's console run `netgate restore <the uploaded file>` and type RESTORE. => After it finishes, NetGate shows the old data (directories, contacts, people).
7. (v1.1) On the container's console run `netgate status`. => Every netgate service, postgresql and redis-server say "active".
