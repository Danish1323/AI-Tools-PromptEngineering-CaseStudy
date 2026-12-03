---
article_id: KB-001
title: Two-Factor Authentication (2FA) & SSO Setup
url: https://help.novacloud.io/articles/kb-001-2fa-sso-setup
category: Security & Authentication
status: approved
version: 3.2
last_updated: 2026-09-15
---

# Two-Factor Authentication (2FA) & SSO Setup

## Overview
NovaCloud Workspace supports Two-Factor Authentication (2FA) on all plans (Starter, Pro, Business, and Enterprise) and SAML 2.0 Single Sign-On (SSO) on Business and Enterprise plans.

## Enabling TOTP Two-Factor Authentication
1. Open **Settings -> Security -> Two-Factor Authentication**.
2. Scan the QR code using an authenticator app such as Google Authenticator, Authy, or 1Password.
3. Enter the 6-digit verification code to confirm enrollment.
4. Download and store your **10 single-use 8-character backup codes** in a secure password manager.

## SMS Verification Policy
NovaCloud Workspace does **not** support SMS-based 2FA due to SIM-swapping security risks. Only TOTP authenticator apps and FIDO2/WebAuthn hardware security keys (YubiKey) are supported.

## Workspace Enforcement & Grace Period
Workspace Admins and Owners can enforce mandatory 2FA under **Admin Console -> Authentication Policies**. When enforced, existing members receive a **7-day grace period** to enroll before login is blocked.

## SAML 2.0 Single Sign-On (SSO)
SAML 2.0 SSO is available exclusively on **Business** and **Enterprise** plans. Supported identity providers include Okta, Microsoft Entra ID, Google Workspace, and OneLogin. When SSO is set to "Required," password login is disabled for all members except the designated emergency **Workspace Owner** break-glass account.
