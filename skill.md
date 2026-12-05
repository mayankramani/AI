# AI Visual Guide Implementation Skill

## Purpose

Use this skill when creating, extending, or repairing an Applied AI learning page in this repository.

The output must follow the existing static-HTML implementation style:

- no framework or build step
- no duplicated global CSS
- plain JavaScript for interactions
- beginner-friendly explanation
- accessible, responsive, and GitHub Pages-compatible
- links and page counts kept in sync

Do not describe or change an existing page until its source HTML, Markdown source, shared stylesheet, hub index, and relevant companion pages have been inspected.

## Repository Map

```text
index.html                         AI/System Design learning hub
README.md                          Markdown catalogue and reading paths
pages/AI/shared.css                Shared AI and System Design visual styles
pages/AI/*.html                    Applied AI visual guide pages
pages/systemdesign/*.html          System Design visual guide pages
*.md                               Source guides for the Markdown catalogue
files/                             Auxiliary or legacy Markdown sources
```

For a new Applied AI guide, the main implementation files are:

1. `pages/AI/<topic-slug>.html`
2. `pages/AI/shared.css`, only when a pattern is genuinely reusable
3. `index.html`, for hub cards and learning navigation
4. `README.md`, for the guide catalogue and reading order
5. `<topic-slug>.md`, when a Markdown source guide is part of the topic

## Implementation Rules

### 1. Start from the existing visual language

Reuse `pages/AI/shared.css` instead of recreating base styles.

Preserve the existing design system:

- Inter for body text
- Space Grotesk for headings and display text
- JetBrains Mono for code and labels
- indigo/purple as the primary brand
- teal for supporting technical concepts
- amber for warnings or trade-offs
- rose for risks and failures
- green for successful states
- fixed translucent navigation
- scroll progress bar
- fade-in section reveals
- large section numbers and level pills
- white cards, thin borders, soft shadows, and rounded corners

Use local page styles only for components unique to that topic.

### 2. Create the complete HTML shell

Every new guide should begin with:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Topic — Zero to Hero</title>
<meta name="description" content="Concise description of the guide.">
<meta name="theme-color" content="#4f46e5">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="shared.css">
</head>
<body>
```

Add an inline SVG favicon when the page should be visually distinct.
Do not depend on external JavaScript or CSS frameworks.

### 3. Use the standard page anatomy

Build pages in this order:

1. Fixed `<nav>` with brand and anchored `<a href="#section-id">` links
2. A visible "AI Hub" link back to `../../index.html`
3. An "All AI Guides" dropdown containing every guide in `pages/AI`
4. `<div class="progress-bar" id="progressBar"></div>`
5. `<header class="hero">`
6. Four or fewer session-stat cards
7. Ordered section dividers
8. `<section class="fade-in">` content blocks
9. Optional comparison, quiz, diagram, or worked-example interactions
10. Footer with related guides and the root learning hub link

Use numeric two-part section IDs instead of inventing inconsistent anchors:

```html
<div class="section-divider fade-in" id="topic">
  <span class="level-pill lvl-beginner">Beginner</span>
  <div class="section-number">01</div>
  <h2>Plain-English heading</h2>
  <p>One-sentence explanation of why this section matters.</p>
</div>
<section class="fade-in">
  <!-- Content -->
</section>
```

Match the difficulty pill to the audience:

- `lvl-beginner`
- `lvl-inter`
- `lvl-advanced`
- `lvl-expert`

### 4. Prefer the established content patterns

Choose components that already exist in the project:

- `.hero` and `.session-info`
- `.cta` with `primary` or `ghost`
- `.section-divider`
- `.diagram-card` and responsive SVG diagrams
- `.prim-grid` / `.prim-card`
- `.cmp-grid` / `.cmp-card`
- `.cmp-table-wrap` / `.cmp-table`
- `.tabstrip`, `.tab-btn`, and `.tab-panel`
- `.deck-grid` / `.deck-tile`
- `.badge-row` / `.badge`
- `.pitfall-grid` / `.pitfall`
- `<details>` accordions
- `.next-links` / `.next-link`

New topic-specific styles belong in the page until the component is used by at least two pages or is clearly a global primitive.

### 5. Make concepts visual and progressive

Every guide should move through this progression:

1. Define the concept in plain language.
2. Explain the problem it solves.
3. Show a small mental model or diagram.
4. Introduce components and responsibilities.
5. Compare alternatives or trade-offs.
6. Provide a worked example or code sample.
7. Explain production failure modes.
8. Link to companion guides and further reading.

Avoid writing a wall of text. Convert sequences, relationships, decisions, and trade-offs into cards, tables, diagrams, timelines, tabs, or accordions.

Keep code examples bounded and commented. Match the repository tone:

- practical
- implementation-oriented
- beginner-to-advanced
- exact about failure modes
- honest about trade-offs

Do not present illustrative values, proprietary claims, or external standards as verified facts without source links or clear labels.

### 6. Implement interactions consistently

Include the scroll progress script on every page:

```js
const progressBar = document.getElementById('progressBar');
window.addEventListener('scroll', () => {
  const h = document.documentElement;
  progressBar.style.width =
    (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100 + '%';
});
```

Include fade-in observation:

```js
const io = new IntersectionObserver(
  entries => entries.forEach(entry => {
    if (entry.isIntersecting) entry.target.classList.add('visible');
  }),
  { threshold: 0.08 }
);
document.querySelectorAll('.fade-in').forEach(el => io.observe(el));
```

Include active navigation updates by mapping anchors to visible section dividers.

For tabs:

- add `role="tablist"` and `role="tab"` only when semantically appropriate
- keep `aria-selected` and `aria-controls` synchronized
- support click and keyboard use
- ensure exactly one tab and one panel are active
- scope handlers to their own tab group
- do not let one tab script modify unrelated tab groups

For accordions and checklists:

- preserve native `<details>` behavior where possible
- use visible labels and no icon-only controls
- update all derived results in one calculation function
- announce dynamic quiz or result changes through `aria-live`

For canvas-based diagrams:

- provide fallback text inside the `<canvas>`
- provide an accessible `role="img"` and `aria-label`
- redraw on relevant input or resize events
- keep visual distinctions separate from meaning in the text
- respect `prefers-reduced-motion`

### 7. Build accessibility into the implementation

- include `<main>` or semantically equivalent grouping where practical
- use one descriptive `<h1>`
- give every `<nav>` an accessible label
- use real `<button>` elements for interactions
- include `aria-live` for dynamic output
- add `aria-label` to SVG diagrams
- use visible `:focus-visible` styles
- hide only decorative icons or SVG elements
- maintain text contrast
- allow horizontal scrolling for wide diagrams and tables
- provide mobile navigation behavior
- do not animate essential content by default
- support `prefers-reduced-motion`

Do not remove the fixed navigation or progress bar without a strong page-specific reason.

### 8. Link every page into the site

When adding or renaming a page:

1. Put the HTML file at `pages/AI/<topic-slug>.html`.
2. Add an index card and at least one anchor link in `index.html`.
3. Update the Applied AI guide count.
4. Add the Markdown source guide link in `README.md` if applicable.
5. Add the guide to the reading path and "How Applied AI guides connect".
6. Add neighboring guide links to the page footer or next-links.
7. Update the root footer list.
8. Check every relative link from the file's directory.

Use the actual relative path:

- From `index.html`: `pages/AI/topic.html`
- From `pages/AI/topic.html`: `shared.css`
- From `pages/AI/topic.html`: companion `topic.html`
- Back to the hub: `../../index.html`
- From the root README: `<topic>.md`

Never leave a CMS guide, removed guide, duplicate, or legacy alias in navigation.
Do not link to a file that does not exist.

### 9. Rename or move safely

Before changing a file name:

- search all HTML and Markdown local links
- update exact relative references
- update the hub card, footer, README, and nav count
- test links from both the source file and the repository root
- preserve the existing file contents unless content removal or correction was explicitly requested

When a new page replaces an old page, do not leave silent redirects or hidden duplicate navigation.

## External Information Policy

Use external sources only to verify factual or current claims.

For standards and protocols:

- link to the primary specification or maintainers
- record the current reviewed date
- distinguish drafts from final specifications
- identify examples as illustrative
- avoid treating vendor blogposts as normative

Do not silently copy copyrighted, proprietary, or licensed full text.
Summarize in original language and link to the authoritative source.

## Validation Checklist

Before completing work, verify:

- [ ] HTML is structurally complete and parseable
- [ ] `shared.css` is the only shared stylesheet
- [ ] every section divider has a matching nav anchor
- [ ] every anchor ID exists
- [ ] every local link resolves
- [ ] every filename and slug uses the correct case
- [ ] progress bar works
- [ ] fade-in elements remain visible if JavaScript fails
- [ ] tabs expose one active panel
- [ ] canvas pages have text and ARIA fallbacks
- [ ] mobile navigation is usable
- [ ] reduced-motion preferences are respected
- [ ] root hub card, footer, README, and counts match
- [ ] no removed guide or CMS reference remains
- [ ] no unrelated content was modified

## Markdown Source Checklist

When mirroring an HTML guide from Markdown:

- preserve the original technical facts
- create an implementation section, if code examples exist
- convert Mermaid flows into readable HTML/SVG explanations
- add an at-a-glance session-stat strip
- add a beginner, intermediate, advanced, and production-failure path
- keep table semantics and labels readable on mobile
- add companion links at the bottom

Do not turn every Markdown heading into a literal section number. Retain the source meaning and create a coherent visual hierarchy.

## Definition of Done

A future AI visual guide is complete when:

1. The topic is understandable from zero experience.
2. A staff-level reader can find trade-offs, failure modes, and production considerations.
3. The implementation matches the existing visual system.
4. The page works without a build tool.
5. All navigation and local links resolve.
6. All hub, README, count, footer, and companion references are synchronized.
7. The implementation is responsive and accessible.
