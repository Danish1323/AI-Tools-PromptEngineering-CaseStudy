---
article_id: KB-004
title: Workspace Roles, Permissions & Guest Access
url: https://help.novacloud.io/articles/kb-004-roles-permissions-guests
category: Workspace Administration
status: approved
version: 3.0
last_updated: 2026-10-05
conflict_group: guest_pricing
---

# Workspace Roles, Permissions & Guest Access

## Workspace Roles
NovaCloud Workspace defines four standard roles:
1. **Owner:** Exactly one Owner per organization. Can manage billing, transfer ownership, configure SSO, and permanently delete the workspace.
2. **Admin:** Can invite/remove members, manage workspace integrations, rotate API keys, and enforce 2FA policies, but cannot delete the workspace or alter billing ownership.
3. **Member:** Can create projects, edit tasks, upload files, and invite project Guests.
4. **Guest:** External collaborators restricted strictly to explicitly shared boards/projects. Guests can view and post comments but cannot create new projects or access workspace settings.

## Guest Seat Allowance & Pricing
Under the unified workspace policy, **Guest seats are free up to 5 guests per paid seat** across Pro, Business, and Enterprise plans. Guests do not consume paid Member licenses as long as the 5:1 ratio is respected.
