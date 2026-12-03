---
article_id: KB-007
title: Slack & GitHub Native Integrations
url: https://help.novacloud.io/articles/kb-007-integrations-slack-github
category: Integrations
status: approved
version: 2.3
last_updated: 2026-10-18
---

# Slack & GitHub Native Integrations

## Slack Integration
Available on **Pro, Business, and Enterprise** plans. Supports bidirectional notifications: task updates post to linked Slack channels, and users can create NovaCloud tasks directly from Slack using the `/novacloud` slash command.

## GitHub Integration
Available exclusively on **Business and Enterprise** plans. Pull Requests and commits referencing a NovaCloud task ID in the format **`NC-123`** automatically link to the task and transition status when merged.

## Disconnecting an Integration
Admins can revoke any integration under **Settings -> Integrations -> Connected Apps**. Disconnecting immediately invalidates the stored OAuth token and halts all webhook notifications.
