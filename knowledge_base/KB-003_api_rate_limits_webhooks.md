---
article_id: KB-003
title: REST API Rate Limits, Pagination & Webhooks
url: https://help.novacloud.io/articles/kb-003-api-rate-limits-webhooks
category: Developer API
status: approved
version: 2.5
last_updated: 2026-10-12
---

# REST API Rate Limits, Pagination & Webhooks

## Authentication
All NovaCloud REST API v2 requests require a Bearer API token sent in the `Authorization: Bearer <token>` header over HTTPS. JSON (`application/json`) is the only supported request and response payload format.

## Rate Limits by Plan
- **Starter Plan:** REST API access is not included.
- **Pro Plan:** **120 requests per minute** per workspace.
- **Business Plan:** **600 requests per minute** per workspace.
- **Enterprise Plan:** **2,400 requests per minute** per workspace, with temporary burst allowance up to 2x for 10 seconds.

When a limit is exceeded, the API returns HTTP status **`429 Too Many Requests`** along with a `Retry-After` header indicating seconds to wait before retrying.

## Pagination
List endpoints use cursor-based pagination with `cursor` and `limit` query parameters. The default `limit` is **25 items** per page, and the maximum allowed `limit` is **100 items** per page.

## Webhook Security & Retries
Every outgoing webhook includes an `X-NovaCloud-Signature` header containing an **HMAC-SHA256** hex digest of the raw request body signed with your webhook signing secret. If your endpoint returns a non-2xx response or times out after **5 seconds**, NovaCloud retries delivery up to **5 times** with exponential backoff over **24 hours**.
