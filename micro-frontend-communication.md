# Cross Micro-Frontend Communication — 5 Techniques

> Split an app by domain into **independent micro-frontends** and you gain autonomy — but lose the easy shared state a monolith gave you. Using a running **Catalog → Cart** example, here are the 5 communication patterns with diagrams, pros, and cons.

| Techniques | Integration Modes | Event Model | Running Example |
| :---: | :---: | :---: | :---: |
| **5** | **2 (Build-time / Run-time)** | **Pub/Sub** | **Catalog → Cart** |

## 00. Why Is This Hard?

In a monolith, Catalog and Cart read from one shared state tree. Once split into separately deployed MFEs, that shared boundary disappears.

```mermaid
flowchart TB
    subgraph Mono["Monolith (shared state is free)"]
        MS["Shared State"] --> MCat["Catalog"]
        MS --> MCart["Cart"]
    end

    subgraph MFE["Micro-Frontends (isolated deployments)"]
        FCat["Catalog MFE<br/>(own deploy)"] -. "How to share cart count?" .- FCart["Cart MFE<br/>(own deploy)"]
    end
```

## 01. Using Props *(Build-Time)*

The container app owns `cartCount`, passes an `onAddToCart` callback to Catalog, and passes `count` down to Cart.

```mermaid
flowchart TB
    C["Container App<br/>state: cartCount = 3"]
    Cat["Catalog MFE<br/>props: onAddToCart()"]
    Cart["Cart MFE<br/>props: count = 3"]

    C -- "callback prop" --> Cat
    Cat -. "calls onAddToCart()" .-> C
    C -- "count prop" --> Cart
```

- **Pros:** Familiar, framework-native component data flow; works with Context to avoid prop drilling.
- **Cons:** Tight coupling between container and MFEs; hard across different frameworks; extra re-renders can hurt performance.
- **Best for:** Build-time integration sharing one framework.

## 02. Platform Storage APIs *(Build + Run-Time)*

A shared utility wraps `localStorage` (browser) or `AsyncStorage` (mobile). MFEs read and write shared keys directly.

```mermaid
flowchart LR
    Cat["Catalog MFE<br/>set('cart.count', 3)"] -- "write" --> S[("Storage Utility<br/>localStorage / AsyncStorage")] -- "read" --> Cart["Cart MFE<br/>get('cart.count')"]
```

- **Pros:** Works on both web and mobile; looser coupling than props.
- **Cons:** Not reactive (no built-in subscriptions); doesn't scale for large apps (must namespace keys); insecure for protected data.
- **Best for:** Small, non-sensitive data shared across MFEs on separate screens that read on mount.

## 03. Browser Custom Events *(Run-Time · Web)*

Uses the browser's built-in `CustomEvent` API on `window` as a lightweight pub/sub bus.

```mermaid
flowchart LR
    Cat["Catalog MFE<br/>dispatchEvent()"] -- "publish" --> W["window<br/>'ADD_TO_CART'<br/>{ count: 3 }"] -- "subscribe" --> Cart["Cart MFE<br/>addEventListener()"]
```

- **Pros:** Native browser API (zero libraries); familiar async event-driven model; scales well as a shared convention.
- **Cons:** Not available for native mobile MFEs; remember to unsubscribe on unmount and subscribe before events fire.

## 04. Custom Message Bus *(Build + Run-Time)*

A shared pub/sub singleton exposing `publish`, `subscribe`, and `unsubscribe` (or a library like Postal.js). Every MFE must share the **same single instance**.

```mermaid
flowchart LR
    Cat["Catalog MFE<br/>bus.publish()"] -- "publish" --> Bus["Message Bus<br/>(single instance · registry)"]
    Bus --> Cart["Cart MFE<br/>subscribe(ADD_TO_CART)"]
    Bus --> Hdr["Header MFE<br/>subscribe(ADD_TO_CART)"]
```

- **Pros:** Front-end equivalent of a microservices message bus; scales well; works on mobile too.
- **Cons:** Requires organizational alignment on event contracts; all MFEs must share one bus instance.

## 05. `postMessage` in iFrames *(Run-Time · iFrames)*

When MFEs are embedded as iframes, the host and framed app exchange data across origin boundaries via `targetWindow.postMessage(data, origin)`.

```mermaid
flowchart LR
    Host["Host Window (Catalog)"] -- "postMessage(data, origin)" --> PM["Cross-Frame Channel"]
    PM -- "onmessage (validate origin!)" --> Frame["iframe: Cart MFE<br/>(separate origin)"]
```

- **Pros:** Works across origins and iframe boundaries; ideal for injecting an MFE into another running app.
- **Cons:** Tied to iframes (often suboptimal for UX/SEO); must strictly validate `event.origin` for security.

## 06. Choosing a Technique

| Technique | Integration | Reactive | Mobile | Coupling | Best For |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Props** | Build-time | Yes | Yes | High | Same framework, ships together |
| **Platform Storage** | Build + Run | No | Yes | Low-Med | Small data, separate screens |
| **Custom Events** | Run-time | Yes | No | Low | Web MFEs on the same page |
| **Message Bus** | Build + Run | Yes | Yes | Low | Scale, cross-platform |
| **postMessage** | Run-time | Yes | N/A | Low | iframe-embedded MFEs |

> **Quick heuristic:** Build-time + one framework → **Props** · Web + run-time → **Custom Events** · Cross-platform at scale → **Message Bus** · iframes → **`postMessage`**. Start simple and pay the setup cost of a bus only when the number of MFEs justifies it.
