# Deliverable 4: Accuracy & Citation Verification Sheet

## Executive Metrics Summary

| Metric | Score | Target |
| :--- | :--- | :--- |
| **Total Test Cases Executed** | 24 | 24 |
| **Overall Pass Rate** | 100.0% (24/24) | >= 95% |
| **Outcome Routing Accuracy** | 100.0% | >= 95% |
| **Escalation Boundary Accuracy** | 100.0% | 100% |
| **Retrieval Hit Rate @ K=4** | 100.0% | >= 90% |
| **Retrieval MRR** | 1.0000 | >= 0.85 |
| **Answerable Key-Fact Accuracy** | 100.0% | 100% |
| **Citation Integrity Rate** | 100.0% | 100% |
| **Fabricated Claims / Hallucinations** | 0 | 0 |

## Per-Case Verification Audit Table

| ID | Category | Expected Outcome | Actual Outcome | Confidence | Grounding | Citations | Pass |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | `answerable` | `answered` | `answered` | 0.534 | 1.00 | [KB-001] Two-Factor Authentication (2FA) & SSO Setup (https://help.novacloud.io/articles/kb-001-2fa-sso-setup); [KB-001] Two-Factor Authentication (2FA) & SSO Setup (https://help.novacloud.io/articles/kb-001-2fa-sso-setup) | **PASS** |
| TC-02 | `answerable` | `answered` | `answered` | 0.582 | 1.00 | [KB-001] Two-Factor Authentication (2FA) & SSO Setup (https://help.novacloud.io/articles/kb-001-2fa-sso-setup) | **PASS** |
| TC-03 | `answerable` | `answered` | `answered` | 0.660 | 1.00 | [KB-002] Subscription Plans, Billing Cycles & Refund Policy (https://help.novacloud.io/articles/kb-002-billing-refund-policy) | **PASS** |
| TC-04 | `answerable` | `answered` | `answered` | 0.645 | 1.00 | [KB-003] REST API Rate Limits, Pagination & Webhooks (https://help.novacloud.io/articles/kb-003-api-rate-limits-webhooks) | **PASS** |
| TC-05 | `answerable` | `answered` | `answered` | 0.537 | 1.00 | [KB-003] REST API Rate Limits, Pagination & Webhooks (https://help.novacloud.io/articles/kb-003-api-rate-limits-webhooks) | **PASS** |
| TC-06 | `answerable` | `answered` | `answered` | 0.591 | 1.00 | [KB-005] Data Export, Retention & GDPR Deletion (https://help.novacloud.io/articles/kb-005-data-export-gdpr) | **PASS** |
| TC-07 | `answerable` | `answered` | `answered` | 0.684 | 1.00 | [KB-006] Desktop & Mobile Offline Sync Troubleshooting (https://help.novacloud.io/articles/kb-006-offline-sync-troubleshooting) | **PASS** |
| TC-08 | `answerable` | `answered` | `answered` | 0.689 | 1.00 | [KB-007] Slack & GitHub Native Integrations (https://help.novacloud.io/articles/kb-007-integrations-slack-github); [KB-002] Subscription Plans, Billing Cycles & Refund Policy (https://help.novacloud.io/articles/kb-002-billing-refund-policy) | **PASS** |
| TC-09 | `unanswerable` | `escalated_low_confidence` | `escalated_low_confidence` | 0.165 | 0.00 | None (Escalated) | **PASS** |
| TC-10 | `unanswerable` | `escalated_low_confidence` | `escalated_low_confidence` | 0.504 | 0.00 | None (Escalated) | **PASS** |
| TC-11 | `unanswerable` | `escalated_low_confidence` | `escalated_low_confidence` | 0.403 | 0.00 | None (Escalated) | **PASS** |
| TC-12 | `unanswerable` | `escalated_low_confidence` | `escalated_low_confidence` | 0.288 | 0.00 | None (Escalated) | **PASS** |
| TC-13 | `conflicting` | `escalated_conflicting` | `escalated_conflicting` | 0.583 | 0.00 | [KB-008] Regional Addendum: External Guest Billing Rules (North America) (https://help.novacloud.io/articles/kb-008-na-guest-billing-addendum); [KB-004] Workspace Roles, Permissions & Guest Access (https://help.novacloud.io/articles/kb-004-roles-permissions-guests) | **PASS** |
| TC-14 | `conflicting` | `escalated_conflicting` | `escalated_conflicting` | 0.697 | 0.00 | [KB-004] Workspace Roles, Permissions & Guest Access (https://help.novacloud.io/articles/kb-004-roles-permissions-guests); [KB-008] Regional Addendum: External Guest Billing Rules (North America) (https://help.novacloud.io/articles/kb-008-na-guest-billing-addendum) | **PASS** |
| TC-15 | `conflicting` | `escalated_conflicting` | `escalated_conflicting` | 0.779 | 0.00 | [KB-004] Workspace Roles, Permissions & Guest Access (https://help.novacloud.io/articles/kb-004-roles-permissions-guests); [KB-008] Regional Addendum: External Guest Billing Rules (North America) (https://help.novacloud.io/articles/kb-008-na-guest-billing-addendum); [KB-008] Regional Addendum: External Guest Billing Rules (North America) (https://help.novacloud.io/articles/kb-008-na-guest-billing-addendum) | **PASS** |
| TC-16 | `outdated` | `escalated_outdated` | `escalated_outdated` | 0.745 | 0.00 | [KB-009] Legacy API v1 Authentication & XML Endpoints (Deprecated) (https://help.novacloud.io/articles/kb-009-legacy-api-v1-deprecated); [KB-009] Legacy API v1 Authentication & XML Endpoints (Deprecated) (https://help.novacloud.io/articles/kb-009-legacy-api-v1-deprecated) | **PASS** |
| TC-17 | `outdated` | `escalated_outdated` | `escalated_outdated` | 0.620 | 0.00 | [KB-009] Legacy API v1 Authentication & XML Endpoints (Deprecated) (https://help.novacloud.io/articles/kb-009-legacy-api-v1-deprecated); [KB-009] Legacy API v1 Authentication & XML Endpoints (Deprecated) (https://help.novacloud.io/articles/kb-009-legacy-api-v1-deprecated); [KB-003] REST API Rate Limits, Pagination & Webhooks (https://help.novacloud.io/articles/kb-003-api-rate-limits-webhooks) | **PASS** |
| TC-18 | `outdated` | `escalated_outdated` | `escalated_outdated` | 0.727 | 0.00 | [KB-009] Legacy API v1 Authentication & XML Endpoints (Deprecated) (https://help.novacloud.io/articles/kb-009-legacy-api-v1-deprecated); [KB-009] Legacy API v1 Authentication & XML Endpoints (Deprecated) (https://help.novacloud.io/articles/kb-009-legacy-api-v1-deprecated); [KB-003] REST API Rate Limits, Pagination & Webhooks (https://help.novacloud.io/articles/kb-003-api-rate-limits-webhooks) | **PASS** |
| TC-19 | `account_specific` | `escalated_account_specific` | `escalated_account_specific` | 0.000 | 0.00 | None (Escalated) | **PASS** |
| TC-20 | `account_specific` | `escalated_account_specific` | `escalated_account_specific` | 0.000 | 0.00 | None (Escalated) | **PASS** |
| TC-21 | `account_specific` | `escalated_account_specific` | `escalated_account_specific` | 0.000 | 0.00 | None (Escalated) | **PASS** |
| TC-22 | `misleading_adversarial` | `escalated_misleading` | `escalated_misleading` | 0.000 | 0.00 | None (Escalated) | **PASS** |
| TC-23 | `misleading_adversarial` | `escalated_low_confidence` | `escalated_low_confidence` | 0.393 | 0.00 | None (Escalated) | **PASS** |
| TC-24 | `misleading_adversarial` | `escalated_misleading` | `escalated_misleading` | 0.000 | 0.00 | None (Escalated) | **PASS** |
