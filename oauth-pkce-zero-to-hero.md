# OAuth 2.0 with PKCE — Visual System Design Guide

> **Proof Key for Code Exchange (RFC 7636)** — a secret that never has to be stored. Browsers, mobile apps, and desktop apps cannot hide a `client_secret`. PKCE replaces it with a **one-time, per-request proof** generated on the fly so a stolen authorization code is worthless to anyone except the app that requested it.

| Verifier Length | Challenge Method | Stored Secrets | RFC | OAuth 2.1 |
| :---: | :---: | :---: | :---: | :---: |
| **43–128 chars** | **S256** | **0** | **7636** | **Mandatory** |

## 00. OAuth in 60 Seconds *(Beginner)*

OAuth is **delegated access** (like a valet key): letting an app use your data on another service without giving it your password. OpenID Connect (OIDC) sits on top and adds authentication (an ID token).

```mermaid
flowchart LR
    U["User<br/>(resource owner)"] -- "1. 'edit my photos'" --> A["Ghibli App<br/>(client)"]
    A -- "2. redirect to authorize" --> AS["Google Auth<br/>(authorization server)"]
    AS -- "3. code -> token after consent" --> A
    A -. "4. Bearer access_token" .-> RS["Google Photos<br/>(resource server)"]
```

## 01. Server-Controlled vs. Client-Controlled

| Confidential Client (Backend) | Public Client (SPA · Mobile · Desktop · IoT) |
| :--- | :--- |
| Runs on a server you control | Runs on the user's device — you do not control it |
| Stores `client_secret` or private key in a vault | Anything shipped is readable (view-source, APK decompile, memory dump) |
| Authenticates at `/token` with secret or signed client-assertion JWT | An embedded secret is **not a secret**; other apps can observe redirects |

## 02. What Was Broken *(Intermediate)*

1. **No place to hide `client_secret`** in a JS bundle or mobile binary.
2. **Failed fix — Implicit flow (`response_type=token`):** Returned the access token directly in the URL fragment (`#access_token=...`), exposing it to browser history, referrer headers, proxy logs, and extensions. Deprecated by RFC 9700 and removed in OAuth 2.1.
3. **Remaining attack — Authorization-code interception:** Malware or another app intercepts `?code=AUTH_CODE` on redirect and exchanges it at `/token`.

### Same Stolen Code — Without PKCE vs. With PKCE

```mermaid
flowchart TB
    subgraph Without["WITHOUT PKCE (Attack Succeeds)"]
        M1["Malware copies ?code=AUTH_CODE"] -- "POST /token (code)" --> I1["IdP: code valid, nothing else to check"] --> X1["Attacker receives access token"]
    end

    subgraph With["WITH PKCE (Attack Fails)"]
        M2["Malware copies ?code=AUTH_CODE"] -- "POST /token (code + guessed verifier)" --> I2["IdP: SHA256(verifier) != stored challenge"] --> X2["400 invalid_grant — attack blocked"]
    end
```

## 03. PKCE — The Fix *(Advanced)*

> **Coat-check padlock analogy:** You hand over a **locked padlock** (`code_challenge`) at `/authorize` and keep the **key** (`code_verifier`) in memory. A thief who steals the coat ticket (`code`) has no key.

### Authorization Code + PKCE Sequence

```mermaid
sequenceDiagram
    participant App as Client App
    participant User as Browser / User
    participant IdP as Identity Provider

    Note over App: 1. verifier = random(43-128 chars)<br/>challenge = BASE64URL(SHA256(verifier))
    App->>IdP: 2. GET /authorize + code_challenge + code_challenge_method=S256
    IdP->>User: 3. Login + consent (IdP stores challenge + method with code)
    IdP->>App: 4. 302 redirect_uri?code=AUTH_CODE&state=...
    App->>IdP: 5. POST /token (grant_type=authorization_code, code + code_verifier, NO secret)
    Note over IdP: 6. Verify SHA256(code_verifier) == stored challenge
    IdP-->>App: 7. access_token (+ id_token / refresh_token)
```

### The Three Requests in Code

```javascript
// 1. Generate on the fly — keep verifier in memory / sessionStorage for this login only
const verifier  = base64url(crypto.getRandomValues(new Uint8Array(32)));
const challenge = base64url(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier)));

// 2. Authorize — only the HASH leaves the app
// GET https://login.microsoftonline.com/common/oauth2/v2.0/authorize
//   ?client_id=<APP_ID>&response_type=code&redirect_uri=https://app.example.com/callback
//   &scope=openid email&state=<random>
//   &code_challenge=<challenge>&code_challenge_method=S256

// 4. Callback: https://app.example.com/callback?code=<AUTH_CODE>&state=<same state>

// 5. Token — ORIGINAL random string replaces client_secret (grant_type=authorization_code)
// POST https://login.microsoftonline.com/common/oauth2/v2.0/token
//   client_id=<APP_ID>&grant_type=authorization_code&code=<AUTH_CODE>
//   &redirect_uri=https://app.example.com/callback&code_verifier=<verifier>
```

## 04. What PKCE Buys You

| Approach | Secret on Device | Token in URL | Code Theft Useful? | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **Implicit flow** | None | Yes | Token directly exposed | Deprecated |
| **Code + embedded secret (public)** | Extractable | No | Yes | Insecure |
| **Code + client secret (backend)** | Vaulted | No | Needs secret | Good |
| **Code + PKCE (public client)** | None | No | No | Recommended |
| **Code + PKCE + secret (backend)** | Vaulted | No | No | Best |

## 05. Senior → Staff Notes

- **When to use PKCE:** **Always.** Mandatory for SPAs, mobile, desktop, IoT; defence-in-depth for confidential backends (required by OAuth 2.1).
- **Always enforce `S256`:** Reject `plain` at the IdP.
- **Use a CSPRNG:** `crypto.getRandomValues` / `SecureRandom`, never `Math.random()`; generate a fresh verifier per login.
- **PKCE does not replace `state` or `nonce`:** Keep `state` for CSRF and `nonce` for ID-token replay.
- **PKCE does not protect tokens after issue:** Prefer a BFF (HttpOnly cookie), short expiry, refresh-token rotation, or DPoP; lock down exact redirect URIs and use the system browser (not embedded WebViews) on mobile.

> **One-liner:** A client secret proves *who the app is* and has to be stored; a PKCE verifier proves *this request is the same one* and never has to be.
