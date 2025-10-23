# Security Guidelines for a Modern Containerized Document Management System

This document defines security best practices and controls for a decoupled, containerized Document Management System (DMS) comprised of a Laravel/Filament v3 frontend, a FastAPI backend, a Celery worker, Redis, and PostgreSQL. It embeds security by design and defense in depth to ensure a resilient, maintainable, and trustworthy application.

---

## 1. Secure Architecture Overview

- **Security by Design:** Integrate security from the outset. Every service—frontend, backend, worker, cache, database—must enforce controls natively.
- **Least Privilege:** Grant each container and database user only the permissions required:
  - Laravel app: only API-call permissions, no direct DB access.
  - FastAPI: read/write on metadata tables, no schema-alter rights.
  - Celery worker: update job status, write results to output volume.
- **Defense in Depth:** Layered controls at the network, application, and data tiers.
- **Container Isolation:** Run services in distinct Docker networks with firewalled ports; avoid running as root in containers.

---

## 2. Authentication & Access Control

### 2.1 Robust Authentication
- **FastAPI JWT:**
  - Use `HS256` or `RS256` with rotated, securely stored keys.
  - Verify `exp`, `nbf`, `iss`, and `aud` claims.
- **Laravel Session Management:**
  - Secure cookies (`HttpOnly`, `Secure`, `SameSite=Strict`).
  - Enforce idle and absolute timeouts.
  - Regenerate session IDs on login/logout to prevent fixation.

### 2.2 Strong Password Policies & MFA
- Enforce minimum length (≥12 chars), complexity rules, and expiration.
- Store passwords using Argon2id or bcrypt with unique salts.
- Offer TOTP-based MFA via Filament.

### 2.3 Role-Based Access Control (RBAC)
- Define roles (`admin`, `editor`, `viewer`) centrally in FastAPI and mirror in Filament.
- Perform server-side authorization checks on every endpoint and UI action.
- Deny-by-default: new endpoints or components must explicitly grant permissions.

---

## 3. Input Validation & Output Encoding

### 3.1 API & Form Inputs
- **Pydantic Models:** Enforce strict types, value ranges, and formats in FastAPI.
- **Laravel Validation:** Use FormRequest classes for server-side rules; never trust client-side validation alone.

### 3.2 File Uploads & Path Handling
- Validate MIME types and file extensions (e.g., only PDF, DOCX, TXT for documents).
- Enforce maximum file size limits in both Laravel and FastAPI.
- Sanitize filenames; reject or normalize suspicious paths to prevent directory traversal.
- Scan uploads with a malware detection service before enqueuing tasks.

### 3.3 Prevent Injection & XSS
- Use parameterized queries in Laravel Eloquent and async/SQLAlchemy in FastAPI.
- Apply context-aware encoding in Filament templates.
- Set a strict Content Security Policy (CSP) to block inline scripts and untrusted sources.

---

## 4. Data Protection & Privacy

### 4.1 Encryption
- **In Transit:** Enforce TLS 1.2+ for all HTTP traffic (frontend ↔ backend) and internal service communication.
- **At Rest:** Enable full-disk encryption on database volumes; encrypt backups.

### 4.2 Secrets Management
- Store environment variables in a secrets manager (e.g., AWS Secrets Manager, Vault), not in plaintext `.env` files.
- Use Pydantic `BaseSettings` to validate presence and formats of secrets.

### 4.3 Logging & Error Handling
- Mask PII in logs; avoid logging document contents or user credentials.
- Return generic error messages to clients; capture detailed trace in a secured logging system.

---

## 5. API & Service Security

### 5.1 HTTPS & Network Security
- Use HTTPS for all incoming requests; redirect HTTP to HTTPS at the proxy layer (e.g., Nginx).
- Limit exposed ports: only 443 for the frontend, 8000 for internal API (accessible by frontend network).

### 5.2 Rate Limiting & Throttling
- Implement per-IP and per-user rate limits in FastAPI (e.g., 100 requests/min).
- Apply Celery task rate limits to prevent worker flooding.

### 5.3 CORS & API Versioning
- Restrict CORS to the authorized frontend origin.
- Prefix API endpoints with `/api/v1/`; increment version for breaking changes.

### 5.4 Principle of Least Exposure
- Return minimal data in responses; avoid sending internal IDs or debug info.
- Use appropriate HTTP verbs and status codes (e.g., POST for uploads, GET for reads).

---

## 6. Web Application Security Hygiene

- **CSRF Protection:** Enable Laravel’s CSRF tokens on all state-changing forms and AJAX calls.
- **Security Headers:** Set in Nginx or Laravel:
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload`
  - `X-Frame-Options: DENY`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: no-referrer`
- **Clickjacking:** Use CSP `frame-ancestors 'none'` or `X-Frame-Options: DENY`.
- **Subresource Integrity (SRI):** For any third-party CDN assets.

---

## 7. Infrastructure & Configuration Management

### 7.1 Container Hardening
- Use minimal base images (e.g., Alpine) with only required packages.
- Run processes as non-root users; drop capabilities.
- Disable SSH & debug endpoints in production images.

### 7.2 Secure TLS Configuration
- Use strong ciphers (ECDHE-RSA with AES-256-GCM).
- Disable legacy TLS/SSL versions (TLS <1.2).

### 7.3 Patching & Updates
- Regularly update base images and dependencies.
- Automate vulnerability scans on container images (e.g., using Clair or Trivy).

---

## 8. Dependency Management

- Maintain lockfiles (`composer.lock`, `requirements.txt` with pinned versions).
- Integrate SCA tools in CI (e.g., Dependabot, Snyk) to detect CVEs.
- Remove unused libraries to minimize the attack surface.

---

## 9. CI/CD Security Practices

- **Least Privilege:** CI runners use scoped tokens with limited permissions.
- **Secrets in CI:** Store secrets in secure variables; avoid printing them in logs.
- **Automated Tests:** Enforce security checks, linting, and artifact scanning (SAST & DAST) before deployment.

---

## Conclusion
By implementing these guidelines—grounded in security by design, least privilege, and defense in depth—the DMS will maintain a strong security posture across all layers: from user interface to background processing and data storage. Regular reviews, automated scanning, and continuous improvement are crucial to adapting to emerging threats.