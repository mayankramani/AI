# Micro-Frontends — Visual System Design Guide

> **Microservices principles, applied to the UI.** Cut a monolithic frontend into **vertical, domain-owned slices** that build, test, and deploy independently — then compose them in a container app shell at runtime.

| ThoughtWorks Radar | Composition Patterns | Integration Modes | Scale Proof | Container |
| :---: | :---: | :---: | :---: | :---: |
| **2016** | **6** | **2** | **100+ MFEs (Capital One)** | **App Shell** |

## 00. What Is a Micro-Frontend? *(Beginner)*

A micro-frontend is a **vertical slice** of the product (UI + logic + backend) owned end-to-end by one team, composed by a **container / app shell**.

### Monolith → Decoupled FE/BE → Micro-Frontends

```mermaid
flowchart TB
    subgraph Mono["1. Monolith (1 repo · 1 deploy · N teams)"]
        MU["UI + Logic"] --> MD["Server + DB"]
    end

    subgraph Dec["2. Decoupled FE/BE (frontend still monolithic)"]
        DSPA["SPA Frontend"] --> DSA["Service A"]
        DSPA --> DSB["Service B"]
    end

    subgraph MFE["3. Micro-Frontends (vertical slices · own repo & deploy)"]
        SCat["Catalog (UI + API)"]
        SCart["Cart (UI + API)"]
        SProf["Profile (UI + API)"]
    end
```

### The Container (App Shell) Stitches Slices Into One UI

```mermaid
flowchart TB
    subgraph Shell["Container App / App Shell (layout · routing · auth · design system)"]
        Hdr["Header MFE — Team Platform"]
        Cat["Catalog MFE (React · catalog.cdn.com)"]
        Chk["Checkout MFE (Angular · checkout.cdn.com)"]
        Prf["Profile MFE (Vue · profile.cdn.com)"]
        Hdr --> Cat
        Hdr --> Chk
        Hdr --> Prf
    end
```

| Shared Library | Micro-Frontend |
| :--- | :--- |
| **Horizontal** utility (buttons, date utils) | **Vertical** product slice (checkout, search) |
| Resolved at **build time** inside your bundle | Fetched at **run time** over the network |
| Shares dependency tree; upgrade requires redeploying consumer | Sandboxed; deployed on its own pipeline anytime |

## 01. Why Micro-Frontends Exist *(Beginner → Mid)*

Micro-frontends solve a **people and delivery** problem first. Below the team-count break-even line, a well-structured monolith wins because MFE setup overhead dominates; past break-even, monolith coordination cost explodes while MFE autonomy stays flat.

- **Key wins:** Decoupled codebases · Independent deployment (no release train) · Domain team autonomy · Org-level delivery scalability · Tech-stack flexibility (at a cost) · Legacy strangling · Fault isolation (error boundaries) · Incremental framework upgrades.
- **Proven at scale:** Capital One (100+ MFEs), IKEA, Netflix Lattice.

## 02. What Problem Does It Actually Solve? *(Intermediate)*

| Monolith Symptom | Root Cause | MFE Mechanism | Outcome |
| :--- | :--- | :--- | :--- |
| Merge conflicts & review queues | N teams, 1 codebase | Repo-per-domain | Parallel work |
| Slow builds & test suites | Unbounded bundle | Smaller, scoped builds | Fast feedback |
| Release train blocks everyone | One deploy artifact | Independent CI/CD per MFE | Ship on demand |
| One bug takes whole app down | Shared runtime | Sandboxing + error boundaries | Contained blast radius |
| Stuck on old framework | Stack lock-in | Per-slice stack choice | Flexibility (at a cost) |
| Rewrite seems only option | No incremental seam | Strangler pattern per route | Migrate slice by slice |
| Nobody owns login page | Layer-based teams | Domain ownership | Clear accountability |

### Strangler Pattern — Modernising Without a Rewrite

```mermaid
flowchart LR
    P1["Phase 1: 100% Legacy App"] --> P2["Phase 2: Legacy Routes +<br/>/cart MFE + /search MFE"] --> P3["Phase 3: New Container Shell<br/>(legacy fully strangled)"]
```

## 03. How Do You Compose Them? *(Advanced)*

| Pattern | Timing | Isolation | SEO | Perf Cost | Best For |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Monorepo** (Nx / Turborepo) | Build-time | None | Good | Low | Pre-break-even teams |
| **iFrames** | Run-time | Total | Poor | High | Legacy & 3rd-party embeds |
| **Web Components** | Both | Shadow DOM | Hydration risk | Medium | Design systems, widgets |
| **Module Federation** | Run-time | Shared scope | CSR-limited | Low-Med | Multi-team product apps |
| **Client Composition** (single-spa) | Run-time | Partial | Weak | Medium | Mixed-framework shells |
| **Server Composition** (SSI / Next / Nuxt) | Run-time | Partial | Best | Server load | Content & commerce pages |

> **Staff heuristic:** Decompose at the **page or feature** level, never the component level.

## 04. Build-Time vs. Run-Time Integration *(The Core Trade-Off)*

> **The test:** Can Team Checkout ship to production **without rebuilding the shell**? If no → build-time. If yes → run-time.

```mermaid
flowchart TB
    subgraph Build["Build-Time (Nx · Turborepo · npm) — seam closes in CI"]
        BA["mfe A"] --> BND["Bundler"]
        BB["mfe B"] --> BND
        BND --> ART["1 Artifact · 1 Deploy"]
    end

    subgraph Run["Run-Time (Module Federation · iframes) — seam closes in browser"]
        BR["Browser Shell"] --> RA["a.cdn.com/remoteEntry.js"]
        BR --> RB["b.cdn.com/remoteEntry.js"]
    end
```

### Decision Flow

```mermaid
flowchart TB
    S["Start: do slices exist?"] --> Q1{"Must teams deploy<br/>independently?"}
    Q1 -- "No" --> BT["Build-Time:<br/>Monorepo (Nx / Turborepo)<br/>boundaries without the tax"]
    Q1 -- "Yes" --> Q2{"Is SEO / first paint<br/>critical?"}
    Q2 -- "Yes" --> SC["Server Composition / SSI<br/>fragments assembled server-side"]
    Q2 -- "No" --> MF["Module Federation / single-spa<br/>(iframes only for hard 3rd-party isolation)"]
```

- **Pragmatic hybrid:** Run-time composition for product slices (`checkout`, `catalog`, `profile`), build-time for the versioned **design system**.
- **Migration path:** Monorepo → extract **one** federated remote → prove pipeline, fallback UI, and contracts → expand.

## 05. Module Federation, Step by Step *(Advanced)*

```mermaid
flowchart LR
    B["Browser<br/>loads shell"] -- "1. load" --> H["Host (Shell)<br/>remotes: { productApp }<br/>shared: react@singleton"]
    H -- "2. fetch manifest" --> M["remoteEntry.js<br/>manifest of exposes"] --> R["Remote (:3001)"]
    H -- "3. dynamic import()" --> C["./ProductList<br/>chunk on demand"] --> R
    H -. "4. reuse or download react" .-> SS["Shared Scope Negotiated"]
```

1. **Expose from remote (`product-app/webpack.config.js`):**

```javascript
new ModuleFederationPlugin({
  name: 'productApp',
  filename: 'remoteEntry.js',
  exposes: { './ProductList': './src/components/ProductList' },
  shared: { react: { singleton: true, requiredVersion: '^18.0.0' } }
})
```

2. **Consume from host (`shell/webpack.config.js`):**

```javascript
new ModuleFederationPlugin({
  name: 'shell',
  remotes: {
    reactApp: 'reactApp@http://localhost:3001/remoteEntry.js',
    angularApp: 'angularApp@http://localhost:3002/remoteEntry.js',
    vueApp: 'vueApp@http://localhost:3003/remoteEntry.js'
  }
})
```

3. **Render lazily behind an error boundary (`shell/src/App.tsx`):**

```tsx
const ProductList = lazy(() => import('productApp/ProductList'));
<ErrorBoundary fallback={<CatalogUnavailable />}>
  <Suspense fallback={<Spinner />}><ProductList /></Suspense>
</ErrorBoundary>
```

4. **Environment-driven, versioned remote URLs:** ``remotes: { productApp: `productApp@${process.env.PRODUCT_APP_URL}/v2/remoteEntry.js` }``
5. **Share state without re-coupling:** Prefer URL state → Custom Events (`window.dispatchEvent(new CustomEvent('product:selected', { detail: { id: 42 } }))`) → federated store last.

## 06. Deployment & Communication *(Senior)*

```mermaid
flowchart LR
    R1["catalog-mfe repo"] --> CI1["build·test·scan"] --> O1["catalog.cdn.com"] --> SH["Container Shell<br/>composes at run time"]
    R2["checkout-mfe repo"] --> CI2["build·test·scan"] --> O2["checkout.cdn.com"] --> SH
    R3["profile-mfe repo"] --> CI3["build·test·scan"] --> O3["profile.cdn.com"] --> SH
```

- **Deployment practices:** Version/hash `remoteEntry.js`, health-check remotes, wrap every remote in `Suspense` + `ErrorBoundary`, keep pipelines strictly independent.
- **Communication order of preference:** URL/routing → Custom events → Message bus → Shared store → `postMessage` (iframes only).

## 07. Limitations & Failure Modes *(Staff)*

Five standing taxes: **Performance** (N bundles, slower first paint) · **Dependencies** (version drift, duplicate React if `singleton` forgotten) · **UX Consistency** (needs a real design system) · **Operations** (distributed debugging, E2E blind spots requiring contract tests + synthetics) · **Organisation** (needs domain ownership, DevOps maturity, and governance).

## 08. Should You Do This? *(Maturity Ladder)*

| Level | Expectation |
| :--- | :--- |
| **Beginner** | Know the shape: shell + remotes, vertical slices, library ≠ MFE. |
| **Mid** | Build one remote, lazy load it, configure `shared: singleton`. |
| **Senior** | Own seams: contracts, versioned entries, error boundaries, events over shared state. |
| **Staff** | Own the trade-off: govern design system & standards, and say *no* when a monolith wins. |

> **The rule:** Adopt micro-frontends when **coordination** is your bottleneck — not when your code is messy.
