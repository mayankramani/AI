# React + TypeScript and GitHub Pages Implementation Plan

## Summary

Convert the existing static learning-site repository into a React + TypeScript application that preserves the complete Applied AI and System Design content, navigation, URL structure, and visual behavior while retaining GitHub Pages as the hosting platform.

This is a content-preservation migration, not a redesign. The implementation should preserve the existing canonical HTML routes and compatibility redirects so that bookmarks and search links continue to work.

## Current implementation analysis

The site is a multi-page static HTML project. It has no JavaScript package manifest, React dependencies, or build tooling today.

| Area | Current state |
| --- | --- |
| Entry page | `index.html` plus `index.page.css` |
| Shared presentation | `pages/shared.css` and `pages/inline-styles.css` |
| Page-specific styles | Adjacent `*.page.css` files under `pages/` |
| Shared behavior | `pages/navigation.js` plus small page-local script blocks |
| HTML content | 32 HTML files |
| Stylesheets | 20 CSS files |
| JavaScript | `pages/navigation.js` plus inline scripts |
| Deployment | Existing GitHub Pages URL in `README.md`: `https://mayankramani.github.io/AI` |
| Validation | Python/`html5lib` checker and GitHub Actions workflow |

`index.html` references 26 unique existing or missing local targets, including:

- Shared assets: `pages/shared.css`, `index.page.css`, `pages/inline-styles.css`, and `pages/navigation.js`
- Applied AI hub and canonical guides under `pages/AI/`
- System Design hub and canonical guides under `pages/systemdesign/`
- Fragment links to deck sections and the local top-level sections

The unique link check found one broken target from the Applied AI hub: `pages/systemdesign/security_architecture.html`. The repository contains `pages/systemdesign/security-identity-flows.html` instead. There are also three references to the missing name in `pages/systemdesign/index.html`.

The existing validator is also reporting pre-migration issues:

- Inline styles in `index.html`
- Embedded or inline styles in several System Design pages
- An HTML entity/parse issue in `pages/systemdesign/e_commerce_system_architecture.html`
- Broken `security_architecture.html` references
- A broken `shared.css` reference in `pages/systemdesign/e_commerce_system_architecture.html`

These findings should be treated as migration prerequisites or acceptance criteria, not ignored as unrelated cleanup.

## Migration scope

### Preserve

- Existing lesson content and diagrams
- Both hub pages and their track-specific navigation
- Every canonical guide route
- Existing fragment identifiers
- Markdown guide source files
- Compatibility redirects for the four legacy AI entry points
- Accessibility behavior and basic keyboard support
- GitHub Pages project-site URL behavior under `/AI/`

### Convert

- HTML pages and reusable page structures into React components
- Inline page behavior into typed React hooks and components
- Shared and page-level CSS into imported CSS modules or a preserved CSS architecture
- `navigation.js` into a React navigation component
- Scroll progress and intersection fade behavior into reusable hooks
- Local HTML links into React Router routes
- Static build and validation into npm scripts and GitHub Actions

### Do not rewrite

- The learning content, guide order, or domain terminology
- Markdown source documents
- The visual system unless a separate design request is approved
- Redirect behavior for legacy URLs

## Recommended architecture

Use Vite, React, and TypeScript with a static build.

```text
src/
  app/
    App.tsx
    routes.tsx
  components/
    Layout/
    GuideMenu/
    SectionDivider/
    LearningDiagram/
    ComparisonTable/
  data/
    hubNavigation.ts
    learningPaths.ts
  pages/
    AppliedAiHub/
    SystemDesignHub/
    guides/
      ai/
      systemdesign/
  styles/
    shared.css
    hub.css
    guides/
public/
  pages/       # redirect or compatibility assets during migration
404.html
vite.config.ts
```

Use React Router in hash mode for the initial migration if route parity is more important than `/page-name` URLs. Hash routing avoids GitHub Pages 404 handling for client-side routes. The preferable end state is a BrowserRouter with a static `404.html` fallback and a generated route list, but only after all routes are tested.

For the project site:

- Set Vite `base: '/AI/'`
- Set all route and asset URLs through the React/Vite base-aware APIs
- Add `404.html` that restores deep links with GitHub Pages route fallback
- Keep existing `/pages/.../*.html` routes during migration and remove them only after the React routes and redirects are verified

## Implementation phases

### Phase 1: Baseline and build foundation

1. Fix or explicitly gate known validation blockers.
2. Add Vite, React, React DOM, React Router, TypeScript, and test tooling.
3. Configure `base: '/AI/'` and static build output.
4. Add npm scripts for dev, build, type-check, test, lint, and validation.
5. Migrate shared CSS into a stable import chain.
6. Add route definitions and a typed guide manifest.

Acceptance: `npm run build` produces a deployable static bundle and the existing pages remain reachable.

### Phase 2: Applied AI hub

1. Convert `index.html` into `AppliedAiHub`.
2. Split repeated cards, timelines, deck tiles, glossary items, FAQ items, and the SVG landscape into components.
3. Move the inline navigation style to a named CSS class.
4. Convert the scroll progress and fade-in behavior to React hooks.
5. Replace `navigation.js` behavior with the shared React guide menu.

Acceptance: the Applied AI hub matches the current desktop/mobile layout and every route and fragment works.

### Phase 3: System Design hub

1. Convert `pages/systemdesign/index.html` and its page CSS.
2. Add the System Design route and track switch behavior.
3. Replace missing `security_architecture.html` links with `security-identity-flows.html`.
4. Fix the `shared.css` reference if still present as a redirect or generated page.

Acceptance: the System Design hub links to all 11 guides and navigation returns to the Applied AI hub.

### Phase 4: Guide pages

Migrate guides one at a time, in the existing reading order:

1. RAG
2. MCP
3. Agentic AI
4. Agentic RAG
5. Knowledge Graphs
6. Context Engineering
7. Harness Engineering
8. Loop Engineering
9. AI-Native SDLC
10. Agent Skills and Harness pages
11. System Design guides

For each guide:

- Preserve the HTML section hierarchy and IDs
- Preserve all diagrams and explanatory text
- Convert page-only scripts and controls to React components
- Preserve Mermaid or SVG rendering behavior
- Add route and fragment tests
- Run visual desktop/mobile comparisons

Do not begin all guide pages simultaneously. Keeping HTML compatibility routes during each conversion limits broken links and allows isolated rollback.

### Phase 5: Deployment and retirement

1. Add a GitHub Actions workflow that installs npm dependencies, type-checks, builds, runs tests, runs the Python validator, and deploys `dist`.
2. Configure GitHub Pages to deploy through Actions.
3. Add route and asset smoke tests for the two hubs and representative guide pages.
4. Add redirect metadata or an HTML redirect page for legacy AI URLs.
5. Remove obsolete static entry pages only after a successful post-deployment link crawl.

## URL and SEO requirements

- Canonical React routes must remain compatible with the existing `.html` URLs.
- Preserve each page title, meta description, Open Graph metadata, favicon, and heading hierarchy.
- Use typed route constants for hubs and guide links.
- Preserve anchor fragments such as `#pipeline`, `#arch`, and `#workflows`.
- Set `lang="en"`, one level-one heading per route, navigation labels, image alternatives, and accessible SVG titles/descriptions.
- Use GitHub Pages-relative paths for CSS, scripts, downloads, and images.
- Add a sitemap or keep the existing static route inventory only if needed for discoverability.

## Testing plan

### Automated

- React component tests for navigation, track switching, FAQ details, and guide cards
- Route tests for every defined hub and guide route
- Build-time TypeScript checks
- Existing `python scripts/validate_site.py`
- Broken-link crawl over built output
- Lighthouse or equivalent accessibility smoke checks
- Mobile and desktop Playwright checks

### Manual

- Desktop and mobile Applied AI hub
- Desktop and mobile System Design hub
- Every page header and guide menu
- Fragment navigation
- Browser back/forward behavior
- Direct loading of deep routes
- GitHub Pages 404 behavior
- External README/font/resource behavior

## GitHub Actions deployment

The deployment workflow should use:

1. `actions/checkout`
2. Node setup with npm caching
3. `npm ci`
4. `npm run typecheck`
5. `npm test -- --run`
6. `npm run build`
7. Python validation of source or built output
8. `actions/upload-pages-artifact`
9. `actions/deploy-pages`

The repository should then use GitHub Pages source "GitHub Actions". The GitHub Pages environment must be allowed to deploy from the default branch or from the release branch chosen by the maintainers.

No backend, secret, or database service is required.

## Effort estimate

The repository is small in build-system complexity but large in content-preservation scope:

| Work item | Estimate |
| --- | ---: |
| Migration foundation and baseline fixes | 2-3 days |
| Applied AI hub conversion | 3-5 days |
| System Design hub conversion | 2-3 days |
| Applied AI guide components/pages | 8-12 days |
| System Design and remaining guide pages | 8-12 days |
| Shared navigation, accessibility, and responsive QA | 3-5 days |
| Tests, broken-link crawl, Pages routing, and deployment | 3-5 days |
| Contingency for layout and script differences | 3-5 days |

**Estimated full-fidelity effort:** 4-6 engineering weeks for one React-aware engineer.

**Lower-risk incremental milestone:** 3-5 days to migrate only the Applied AI hub, establish Vite/React/TypeScript/GitHub Pages deployment, and keep existing HTML pages under compatible routes.

**Fastest visual prototype:** 1-2 days for a React shell and one hub, but this is not a production migration and should not retire the static site.

## Risk register

| Risk | Likelihood | Mitigation |
| --- | --- | --- |
| Guide-specific scripts behave differently in React | Medium | Migrate one guide at a time; use isolated components and browser tests |
| Large inline SVG or page CSS is lost during conversion | Medium | Use HTML-to-component snapshots and visual diff tests |
| Project-site base path breaks assets or deep links | High | Centralize route/base helpers and test direct deep URLs |
| Existing accessibility and broken-link issues block release | Medium | Fix baseline validation blockers before page retirement |
| Content drift while pages are duplicated | Medium | Keep legacy HTML routes until all React routes pass parity checks |
| External font availability changes appearance | Low | Use existing fallbacks and self-host fonts if reproducibility becomes a requirement |

## Definition of done

- `npm run typecheck`, `npm test`, `npm run build`, and `python scripts/validate_site.py` pass
- Both hubs and all 32 HTML routes have React equivalents or verified redirects
- Every unique link and fragment in the current site resolves
- Desktop and mobile visual checks pass for both hubs and representative guide pages
- Direct GitHub Pages deep-link loads work
- Deployments run through GitHub Actions
- Legacy `.html` URLs continue to work or redirect intentionally
- The static learning content remains unchanged except for corrected broken links
