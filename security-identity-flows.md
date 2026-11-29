# Security — Draw the Flows, Defend the Boundaries

> **Who you are, what you may do, and where the attacker gets in.** Authentication identifies the user (once, at the IdP). Authorization decides access to a specific resource (on every request, at the resource). OIDC is an authentication layer on top of OAuth 2.0.

| OAuth Roles | Steps to Protected API | JWT Checks | AppSec Threats | Tokens in Browser (BFF) |
| :---: | :---: | :---: | :---: | :---: |
| **4** | **12** | **5** | **10** | **0** |

## 00. AuthN vs. AuthZ *(Foundation)*

> **Airport analogy:** Your **passport** (ID token) proves who you are to the airline (client). Your **boarding pass** (access token) gets you onto one flight (`aud`) in one seat class (`scope`). Your **frequent-flyer card** (refresh token) only works at the airline desk (token endpoint).

| Authentication (AuthN) | Authorization (AuthZ) |
| :--- | :--- |
| Question: **who** is this? | Question: may they do **this, to this object**? |
| Done **once** at the IdP (password, MFA, passkey, federation) | Done on **every request** at the resource |
| Result: session + ID token | Inputs: scopes, roles, and object ownership |
| Failure: `401 Unauthorized` | Failure: `403 Forbidden` (or `404` to avoid leaking existence) |

## 01. Browser → IdP → Protected API (BFF Flow)

Authorization Code + PKCE run by a confidential BFF. Front-channel steps (1–5, 9, 12) pass through the browser; back-channel steps (6–7, 10) stay server-to-server so tokens never enter the browser.

```mermaid
sequenceDiagram
    participant B as Browser (User Agent)
    participant F as BFF (Confidential Client)
    participant I as IdP (Authorization Server)
    participant A as Orders API (Resource Server)

    B->>F: 1. GET /login
    F->>B: 2. 302 -> /authorize + state, nonce, PKCE challenge
    B->>I: 3. User signs in (MFA / SAML-brokered SSO)
    I->>B: 4. 302 -> /callback?code&state
    B->>F: 5. GET /callback?code&state
    F->>I: 6. [Back-channel] POST /token: code + code_verifier
    I-->>F: 7. [Back-channel] ID + access + refresh tokens
    Note over F: 8. Check state, nonce, ID token -> Set-Cookie __Host-sid
    B->>F: 9. GET /api/orders (cookie + CSRF header)
    F->>A: 10. [Back-channel] Authorization: Bearer <access token>
    Note over A: 11. Verify JWKS sig · iss · aud · exp · scope · owner
    A-->>B: 12. 200 OK (only this customer's orders)
```

| Check in Flow | What It Stops |
| :--- | :--- |
| `state` (step 2 → 5) | Login CSRF (attacker injecting their own auth code) |
| PKCE `code_verifier` (step 6) | Stolen/intercepted authorization code exchange |
| `nonce` in ID token (step 8) | Replaying an old ID token |
| Exact `redirect_uri` match | Open redirect leaking the code |
| `__Host-` HttpOnly, Secure, SameSite cookie | Session theft by XSS and CSRF |
| `aud=orders-api` + owner check (step 11) | Cross-API token confusion & BOLA |

## 02. 12 Identity & Access Concepts

### Four Credentials Compared

| Credential | Audience | Proves | Lifetime | Lives (BFF Design) |
| :--- | :--- | :--- | :--- | :--- |
| **ID token** | Client (`aud=client_id`) | User signed in at time *t* | Minutes; used once | BFF only, then discarded |
| **Access token** | API (`aud=orders-api`) | Client may call API with scopes for `sub` | 5–15 min | BFF session store |
| **Refresh token** | Authorization server | Client may mint new access tokens | Hours–days; rotated | Encrypted, server-side only |
| **Session cookie** | BFF | Browser has an active session | 30 min idle / 12 h max | Browser, HttpOnly |

### Key Rules & Validation Code

1. **AuthN vs. AuthZ:** AuthN once at IdP; AuthZ on every request at the resource.
2. **OAuth 2.0 Flows:** Authorization Code + PKCE for users, Client Credentials for machines, Device Code for TVs/CLIs. Drop Implicit and Password (ROPC) grants (RFC 9700 / OAuth 2.1).
3. **PKCE:** Random `code_verifier`, `S256` challenge, exact `redirect_uri`, `state` + `nonce`.
4. **OIDC & ID Tokens:** Never send ID tokens to APIs; identify users by `iss + sub` (not `email`).
5. **Access vs. Refresh Tokens:** Keep access tokens short-lived; keep refresh tokens server-side and rotate with reuse detection.
6. **JWT Validation:** Allow-list `alg`, fetch key by `kid` from trusted JWKS, verify signature, exact `iss`, `aud`, `exp`/`nbf` (≤60 s skew), and `typ=at+jwt`:
   ```javascript
   const JWKS = createRemoteJWKSet(new URL('https://id.example.com/.well-known/jwks.json'));
   const { payload } = await jwtVerify(token, JWKS, {
     issuer: 'https://id.example.com/', audience: 'orders-api',
     algorithms: ['RS256'], typ: 'at+jwt', clockTolerance: 60
   });
   ```
7. **JWKS & Key Rotation:** Publish new key → wait ≥ 1 cache TTL → sign with new key → keep old key until max token lifetime expires → remove. Cache JWKS and rate-limit refetches on unknown `kid`.
8. **Scopes, Roles & Resource-Level AuthZ:** Effective permission is the intersection of all three:
   ```javascript
   requireScope(token, 'orders.read');
   const order = await db.one(
     'SELECT * FROM orders WHERE id = $1 AND customer_id = $2', [id, token.customer_id]);
   ```
9. **Client Credentials (M2M):** Use `private_key_jwt`, mTLS, or workload identity per audience; use RFC 8693 Token Exchange when acting on behalf of a user.
10. **SAML Federation:** Enterprise SSO via signed XML assertions; commonly brokered into OIDC via a CIAM layer. Validate `Audience`, `Recipient`, `NotOnOrAfter`, `InResponseTo`.
11. **Browser Session vs. Token-in-Browser:** Cookie session through a BFF prevents XSS token exfiltration and enables instant revocation.
12. **BFF Trade-Offs:** Keeps tokens off the browser, but requires a stateful session store, CSRF defence, and CSP (XSS can still *use* an open session).

## 03. 10 Application Security Threats

| Threat | Defence | Verification |
| :--- | :--- | :--- |
| **1. XSS** | Auto-escaping, DOMPurify for CMS rich text, block `javascript:` URLs, nonce CSP, Trusted Types, HttpOnly cookies | CSP violation reports, SAST, DAST |
| **2. CSRF** | `SameSite=Lax/Strict`, anti-CSRF token or custom header, `Origin`/`Sec-Fetch-Site` checks, no state changes on GET | Cross-origin form POST test |
| **3. CORS** | Explicit origin allow-list, never `*` with credentials, reject `null`, omit CORS on same-origin BFF routes | Attacker-origin header test |
| **4. SQL Injection** | Parameterised queries / ORM bindings, allow-list sort identifiers, least-privilege DB user | SAST taint rules, DB permission review |
| **5. SSRF** | Destination allow-list, resolve DNS & block private/loopback/link-local (`169.254.169.254`), pin IP, re-check redirects, egress proxy, IMDSv2 | Egress logs & denied alerts |
| **6. Cookies & CSP** | `__Host-` prefix (`Path=/; Secure; HttpOnly; SameSite=Lax`) + strict nonce CSP (`script-src 'nonce-...' 'strict-dynamic'`) | CI header scanner, CSP reports |
| **7. Secrets** | Vault + workload identity, automated rotation, short-lived creds, zero secrets in frontend env vars | Secret scanning + push protection |
| **8. BOLA (OWASP API #1)** | Take `customer_id`/`tenant_id` from validated token, filter in DB query, deny by default, return `404` | 2-user authZ tests, sequential-ID scan alerts |
| **9. Sensitive Logging** | Structured allow-list logging; redact `Authorization`, `Cookie`, token query params; restrict access/retention | Automated log sample PII/token scans |
| **10. Threat Modelling** | Data-flow diagram + trust boundaries + STRIDE on every design review | Mitigations tracked to done |

## 04. Trust Boundaries & STRIDE

```mermaid
flowchart LR
    BR["Browser"] -- "B1: TLS/HSTS · WAF · CSP" --> ED["Edge"]
    ED -- "B2: __Host- cookie · CSRF · Origin" --> BFF["BFF"]
    BFF -- "B3: Bearer token (aud · scope · short exp)" --> API["API"]
    API -- "B4: mTLS · client creds / token exchange" --> SVC["Internal Svc"]
    SVC -- "B5: Least-priv DB · param queries · owner filter" --> DB[("Database")]
    SVC -- "B6: Signed webhooks · SSRF allow-list · vault" --> EXT["3rd Party"]
```

| STRIDE | Threat | Primary Control |
| :--- | :--- | :--- |
| **S**poofing | Pretending to be a user or service | OIDC, MFA, mTLS, signed tokens |
| **T**ampering | Changing data in transit or at rest | TLS, signatures, parameterised queries |
| **R**epudiation | "I never did that" | Tamper-evident audit log |
| **I**nformation disclosure | Leaking data | Object-level authZ, encryption, log redaction |
| **D**enial of service | Exhausting resources | Rate limits, quotas, timeouts, caching |
| **E**levation of privilege | Gaining unauthorised rights | Deny by default, least privilege, per-service checks |

## 05. 6 Interview Drills

1. **Draw browser login → IdP → protected API:** Walk the 12-step BFF flow, separate front vs. back channel, and explain `state`, PKCE, `nonce`, `redirect_uri`, cookie flags, `aud`, and owner checks.
2. **Why APIs must reject ID tokens:** `aud=client_id` (not the API), no delegated scopes, causes cross-app token confusion; require `aud=your-api` and `typ=at+jwt`.
3. **Gateway auth vs. service authZ:** Gateway checks validity/rate limits/coarse scopes, but only the resource owner knows who owns order 123; internal traffic can bypass the gateway.
4. **Preventing cross-customer access (BOLA):** Derive tenant/customer from the validated token, enforce `WHERE id = $1 AND customer_id = $2` across APIs/exports/search/GraphQL, return `404`.
5. **Securing CMS preview links:** Require editor SSO by default; shareable links must be signed, short-lived, single-doc scoped; swap token for an HttpOnly draft cookie and redirect immediately (`Referrer-Policy: no-referrer`, `Cache-Control: private, no-store`, `X-Robots-Tag: noindex`).
6. **Signing key rotation:** Pre-publish new key in JWKS → start signing → keep old key until max token expiry → remove. Rate-limit JWKS refetches on unknown `kid`; for compromised keys, remove immediately.

> **The rule:** Authenticate **once** at the edge of trust, then authorise **every request** at the resource that owns the data.
