---
name: learning-site-maintenance
description: Maintain this repository's static Applied AI and System Design learning site. Use when editing hub pages, topic explanations, shared or page-specific styles, guide navigation, diagrams, accessibility, or site validation.
---

# Learning site maintenance

Use this workflow for changes to the interactive learning site. Repository-wide constraints are in `AGENTS.md`.

## Before editing

1. Identify whether the target is the Applied AI hub, System Design hub, or a canonical topic page.
2. Read the target page and its neighboring styles. Check links to and from the affected guide before renaming files or IDs.
3. Keep changes scoped to the requested topic and preserve existing lesson content and interactive behavior.

## Implementing changes

- Put shared presentation in `pages/shared.css`; use the adjacent `.page.css` file for page-specific rules.
- Use semantic classes instead of static inline styles or embedded style blocks. Do not extend the generated compatibility rules in `pages/inline-styles.css`.
- When adding or renaming a guide, update `pages/navigation.js` and the relevant hub links. Check paths from the hub, AI pages, and System Design pages.
- Keep the four legacy AI entry points as redirects to their canonical pages under `pages/AI/`.
- Organize explanations from the learner's question or problem through the core model, a worked example, trade-offs, and pitfalls.
- For diagrams, use the shared diagram components. Provide an accessible SVG name and description; keep essential meaning in nearby text and allow wide visuals to scroll on narrow viewports.
- Make controls keyboard-operable and ensure links, buttons, images, and navigation have accessible names or alternatives.

## Verify

1. Run `python scripts/validate_site.py` to check HTML parsing, local links and assets, fragments, duplicate IDs and attributes, and basic accessible names.
2. For changes to layout, styles, or navigation, open the affected page and verify desktop and mobile behavior. Check menu link destinations and browser console errors.
3. Update README documentation when the site's structure or validation workflow changes.
