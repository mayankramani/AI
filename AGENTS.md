# Repository guidance for coding agents

This repository is a static learning site with two tracks: Applied AI and System Design. Preserve the existing explanations and navigation unless a task explicitly asks to change them.

## Project layout

- `index.html` is the Applied AI hub; `pages/systemdesign/index.html` is the System Design hub.
- Canonical topic pages live in `pages/AI/` and `pages/systemdesign/`.
- The top-level pages `pages/AgenticAI.html`, `pages/MCP-zero-to-hero.html`, `pages/agentic-rag-zero-to-hero.html`, and `pages/rag-zero-to-hero.html` are compatibility redirects. Edit their canonical versions under `pages/AI/` instead.
- Markdown learning guides are maintained separately at the repository root and under `files/`.

## HTML, CSS, and navigation

- Use `pages/shared.css` for styles shared across tracks. Put page-only styles in the adjacent `<page-name>.page.css` file and link it after the shared stylesheet.
- Do not add HTML `style` attributes or embedded `<style>` blocks. Prefer named classes in the relevant stylesheet. `pages/inline-styles.css` contains extracted compatibility classes; avoid adding new rules there.
- Dynamic values such as progress widths should use the page's existing data-driven approach and stay accessible without JavaScript where practical.
- `pages/navigation.js` builds the common guide menu from the page path. Update its guide list when adding, removing, or renaming a topic, and preserve working links from both hubs.
- Keep navigation landmarks labeled, use descriptive link and button names, give images alternative text, and retain a logical heading hierarchy.

## Learning content and diagrams

- Explain acronyms on first use and build from purpose to mechanism, examples, trade-offs, and common failure modes.
- Prefer diagrams that clarify a relationship or sequence. Give SVG diagrams an accessible name and description with `<title>`/`<desc>` and `aria-labelledby`; use the shared `.learning-diagram` or `.diagram-card` styles so wide diagrams remain scrollable on small screens.
- Keep diagrams supplementary: the surrounding text should still explain the key idea.

## Validation

- Run `python scripts/validate_site.py` after HTML, link, navigation, or accessibility changes. Install `requirements-dev.txt` in a virtual environment if `html5lib` is unavailable.
- For visual changes, smoke-test the affected hub and one representative topic page at desktop and mobile widths.
- Update this guidance or the README when project structure or validation commands change.
