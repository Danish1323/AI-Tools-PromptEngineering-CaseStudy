---
article_id: KB-009
title: Legacy API v1 Authentication & XML Endpoints (Deprecated)
url: https://help.novacloud.io/articles/kb-009-legacy-api-v1-deprecated
category: Developer API
status: outdated
version: 1.0
last_updated: 2024-04-01
deprecated_date: 2025-06-01
superseded_by: KB-003
---

# Legacy API v1 Authentication & XML Endpoints (Deprecated)

> **DEPRECATION NOTICE:** API v1 and all XML endpoints were permanently retired on **June 1, 2025**. Do not use these instructions for active integrations; migrate to REST API v2 (KB-003).

## Legacy Basic Authentication (Retired)
API v1 previously accepted HTTP Basic Auth (`username:password`) over `/api/v1/xml/tasks` and returned `application/xml` responses with a fixed rate limit of 60 requests/minute. These endpoints now return `410 Gone`.
