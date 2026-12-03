---
article_id: KB-006
title: Desktop & Mobile Offline Sync Troubleshooting
url: https://help.novacloud.io/articles/kb-006-offline-sync-troubleshooting
category: Troubleshooting & Apps
status: approved
version: 1.9
last_updated: 2026-09-28
---

# Desktop & Mobile Offline Sync Troubleshooting

## Offline Mode Requirements
Offline editing requires NovaCloud Desktop or Mobile app **version 4.2 or higher**. Offline mode stores an encrypted local **SQLite cache** up to **500 MB** on your device.

## Sync Conflict Resolution
- **Task Metadata (status, assignee, due date):** Uses **Last-Write-Wins** based on server UTC sync timestamp.
- **Rich-Text Documents:** Creates a parallel duplicate document titled **`[Conflict Copy - YYYY-MM-DD]`** so no edits are overwritten silently.

## Fixing Stuck Offline Queues Safely
If changes remain stuck in "Pending Sync":
1. Check **Settings -> Sync Diagnostics** to confirm there are pending local mutations.
2. Do **not** sign out or uninstall before exporting unsynced drafts, as signing out wipes the local SQLite cache.
3. Click **Force Re-Sync Now** while connected to a stable network, or export drafts as Markdown first before clicking **Reset Local Cache**.
