# React — Architecture, Browser Behaviour & Performance

> **Mental models instead of memorised hook definitions.** Replace three wrong assumptions — that *rendering* updates the DOM, that state *changes* during a render, and that *effects* are lifecycle methods — and apply them to hydration, SEO, Core Web Vitals, and profiling.

| Pipeline Steps | Core Concepts | Public-Web Topics | LCP Target (p75) | INP Target (p75) |
| :---: | :---: | :---: | :---: | :---: |
| **3 (trigger · render · commit)** | **10** | **9** | **≤ 2.5 s** | **≤ 200 ms** |

## 00. Render Is Not Commit *(Foundation)*

React separates *working out* what the UI should look like (**Render** — pure, interruptible, runs twice in StrictMode dev) from *applying* DOM diffs (**Commit** — synchronous) and synchronising external systems (**Effects** — run after paint; `useLayoutEffect` runs before paint).

```mermaid
flowchart LR
    T["1. Trigger<br/>first load · setState"] --> R["2. Render<br/>call components · diff<br/>(pure · interruptible)"]
    R --> C["3. Commit<br/>apply DOM diffs<br/>(same output -> no DOM change)"]
    C --> P["4. Browser Paint<br/>pixels on screen<br/>(useLayoutEffect runs before)"]
    P --> E["5. Effects<br/>cleanup old -> setup new<br/>(sync external systems)"]
```

> **Architect, builder, electrician analogy:** **Render** is the architect redrawing the plan. **Commit** is the builder changing only differing walls. **Effects** are the electrician connecting to the city grid (disconnecting the old address via cleanup first).

## 01. 10 Core Concepts

1. **Render vs. Commit:** Pure calculation in render; external side effects in `useEffect`. *"A re-render isn't a DOM update. If the output is the same, the commit does nothing."*
   ```jsx
   const total = items.reduce((s, i) => s + i.price, 0); // pure: OK in render
   useEffect(() => { document.title = 'Total ' + total; }, [total]); // external: effect
   ```
2. **State Snapshots, Batching & Functional Updates:** Each render sees a fixed snapshot; React 18 batches updates. Use updater functions when next state depends on previous state:
   ```jsx
   setCount(c => c + 1);
   setCount(c => c + 1); // +2
   ```
3. **Component Identity & Keys:** State binds to tree position + type + `key`. Never use array index keys on reordered lists; change `key` intentionally to reset state (`<ProfileForm key={userId} />`).
4. **State Ownership & Avoiding Duplicated State:** Store minimal state (`selectedId`), derive the rest during render (`const fullName = first + ' ' + last`).
5. **Effect Dependencies, Cleanup & Stale Closures:** Effects start/stop synchronisation keyed by dependencies:
   ```jsx
   useEffect(() => {
     const conn = connect(roomId);
     return () => conn.disconnect();
   }, [roomId]);
   ```
6. **Race Conditions in Async Requests:** Always cancel or ignore stale responses (or use a query library):
   ```jsx
   useEffect(() => {
     const ctrl = new AbortController();
     fetch('/api/search?q=' + q, { signal: ctrl.signal })
       .then(r => r.json()).then(setResults).catch(() => {});
     return () => ctrl.abort();
   }, [q]);
   ```
7. **Context vs. Local State vs. External Stores:** Context is dependency injection for rarely changing values (memoise its value); use external stores with selectors (`useStore(s => s.user)`) for fast-changing shared state.
8. **Server State vs. Client/UI State:** Server state is a cache — use TanStack Query or framework loaders (`useQuery({ queryKey: ['product', id], queryFn })`), not `useEffect` + `useState`.
9. **Error Boundaries:** Catch render errors in independent subtrees (`<ErrorBoundary fallback={<ReviewsUnavailable />}><Reviews /></ErrorBoundary>`). Handle event/async errors separately.
10. **TypeScript Contracts:** Use discriminated unions so invalid prop combinations fail at compile time:
    ```ts
    type ButtonProps = React.ComponentPropsWithoutRef<'button'> &
      ({ variant: 'link'; href: string } | { variant?: 'primary' | 'ghost'; href?: never });
    ```

## 02. Where Should This State Live?

```mermaid
flowchart LR
    L1["1. Local<br/>useState"] --> L2["2. Lifted<br/>Common Parent"] --> L3["3. URL<br/>Query String"] --> L4["4. Context<br/>Theme / Locale / User"] --> L5["5. External Store<br/>Selectors"] --> L6["6. Server Cache<br/>Query Library"]
```

Start at rung 1 and move up only with a concrete reason. Avoid copying props into state, storing whole objects instead of IDs, or putting API responses into a manual global store.

## 03. React on a Public Website

### Core Web Vitals (p75 Field Targets)

| Metric | Good (p75) | Measures | Common React Causes |
| :--- | :---: | :--- | :--- |
| **LCP** | **≤ 2.5 s** | When main content appears | Client-only hero, lazy-loaded hero image, slow TTFB, render-blocking JS |
| **INP** | **≤ 200 ms** | Responsiveness to click/keypress | Heavy hydration, re-rendering whole lists per keypress, long tasks |
| **CLS** | **≤ 0.1** | Layout shift | Images missing dimensions, late banners, font swaps, mismatched skeletons |

### Nine Public-Web Engineering Areas

1. **SSR, CSR, SSG & Hydration:** SSG for stable pages, SSR for request-varying pages, CSR for signed-in apps; avoid hydration mismatches (`Date.now()`, `window`); stream with Suspense and Server Components.
2. **SEO & Structured Data:** Single `rel="canonical"`, server-side 301s, `hreflang`, JSON-LD (`Product`, `BreadcrumbList`), sitemaps.
3. **i18n & Locale Routing:** Put locale in the URL path (`/en-us/`), treat `Accept-Language` as a suggestion (not forced redirect), use `Intl`/ICU, logical CSS for RTL, load only active locale strings.
4. **Accessibility:** Semantic HTML first, move focus on route change, trap/restore focus in modals, skip links, axe in CI + keyboard/screen-reader walkthroughs.
5. **Core Web Vitals:** Server-render & preload hero (`fetchpriority="high"`, never `loading="lazy"`); break up long tasks (`useTransition`/`useDeferredValue`); set explicit image `width`/`height`.
6. **Code Splitting & Images:** Route-level splitting, `React.lazy` below the fold, bundle analyser for duplicate deps, AVIF/WebP + `srcset`/`sizes`, CI JS kB budgets.
7. **Caching & Waterfalls:** Immutable hashed assets, short HTML cache; move fetches to route loaders with `Promise.all` instead of fetch-on-render waterfalls.
8. **Design Systems:** Tokens → primitives → components → patterns; semver + changesets, codemods, Storybook visual regression, CODEOWNERS.
9. **Micro-Frontends:** Split by domain/route (not component), share React as singleton, use server composition when SEO matters.

## 04. 7 Interview Drills

1. **Diagnose a slow product page:** Define metric from RUM/CrUX (LCP/INP/TTFB), split LCP into TTFB + load delay + load duration + render delay, repro with prod build + 4× CPU throttle + React Profiler, fix one cause, re-measure.
2. **Why a component renders repeatedly:** Own state, parent re-render, changing context value object, subscribed store, changing `key`, or StrictMode (dev only). Fix structure (move state down, `children` pattern, split context) before `memo`.
3. **When to avoid `useEffect`:** Derived values (compute in render), user events (event handler), resetting state (use `key`), data fetching (query library/loader), chaining state updates.
4. **When memoization helps:** Profiler proves >~1 ms calculation, `memo` child with non-primitive props, or effect dependency. Useless on cheap work or if any single prop is an unstable object/callback.
5. **Micro-frontends for a CMS site?** Not by default — use a modular monorepo unless multi-team release coordination is the measured bottleneck or strangling legacy routes.
6. **Preserving CMS preview in a decoupled frontend:** `/api/preview?secret=...&slug=...` sets a signed draft-mode cookie → bypasses SSG/CDN with `Cache-Control: private, no-store` → fetches draft via server-only token using the same components → protected by auth + `noindex`.
7. **Keeping shared UI components compatible:** TypeScript types are the public API; prefer additive optional props, semver + changesets, dev deprecation warnings + codemods, React as `peerDependency`, isolated CSS, Storybook visual diffs.

## 05. Profile Lab: Find the Real Bottleneck

Loop: **Measure → Find Cause → Change One Thing → Re-Measure**.

```tsx
// ProductList.tsx — defer filtering & memoise cards with stable props
const deferredQuery = useDeferredValue(query);
const visible = useMemo(() => filterProducts(products, deferredQuery), [products, deferredQuery]);
const ProductCard = memo(Card);

// Hero.tsx — eager high-priority LCP image with explicit dimensions
<img src={hero.src} width={1200} height={600} fetchPriority="high" alt={hero.alt} />
```

| Measurement (Illustrative) | Before | After | What Changed |
| :--- | :---: | :---: | :--- |
| **INP: typing in filter** | 480 ms | 120 ms | `useDeferredValue` + memoised cards |
| **Profiler commit / keypress** | 180 ms | 14 ms | Cards skip re-render (stable props) |
| **LCP (mobile, lab)** | 4.1 s | 2.2 s | Hero not lazy-loaded, `fetchPriority="high"` |
| **CLS** | 0.18 | 0.02 | Explicit image `width` and `height` |
