# Part 4: Copy-Pasteable React Harness Starter Templates

Drop these starter files into your React repository to immediately practice **House Rules**, **Scoped Instructions**, **Agent Skills**, and **Deterministic Hooks**.

---

## 1. Recommended Repository Structure

```text
your-react-repo/
├── AGENTS.md                                      # Canonical house rules (Codex, Copilot, Cursor)
├── CLAUDE.md                                      # Imports @AGENTS.md for Claude Code
├── .claude/
│   └── settings.json                              # Deterministic lifecycle hooks (Prettier, safety)
└── .github/
    ├── copilot-instructions.md                    # Optional: points Copilot to AGENTS.md
    ├── instructions/
    │   ├── ts-react.instructions.md               # Path-scoped rules for *.tsx components
    │   └── test.instructions.md                   # Path-scoped rules for *.spec.tsx tests
    └── skills/
        └── new-react-component/
            ├── SKILL.md                           # On-demand recipe for scaffolding components
            └── scripts/
                └── verify-component.sh            # Verification sensor script
```

---

## 2. House Rules (`AGENTS.md` & `CLAUDE.md`)

Keep this file **short and high-signal** because it loads on every single session.

### `AGENTS.md`
```markdown
# Repository House Rules

## Stack & Commands
- Package manager: `pnpm` (never use `npm` or `yarn`).
- Monorepo / Runner: `pnpm nx test <project>`, `pnpm nx lint <project>`, `pnpm nx build <project>`.
- Always run affected tests and type-checking before handing off a change.

## Architecture Boundaries
- Presentational UI components live under `src/components/` and must be stateless/controlled via props.
- Data fetching and business logic live in `src/hooks/` or `src/services/`. Never call `fetch` or API clients directly inside UI components.
- Never import server/backend packages into frontend apps.

## Safety & Workflow
- Ask before modifying public API contracts, shared design-system tokens, or database schemas.
- Prefer small, focused diffs. Do not refactor unrelated files.
```

### `CLAUDE.md`
Use `@AGENTS.md` to maintain a single source of truth without duplicating rules:
```markdown
@AGENTS.md

## Claude-Specific Notes
- When a task spans more than 3 files, write a short plan to `plan.md` before editing.
```

---

## 3. Path-Scoped Rules (`.github/instructions/`)

These files only load when the agent touches files matching the `applyTo` glob pattern.

### `.github/instructions/ts-react.instructions.md`
```markdown
---
applyTo: "src/**/*.ts,src/**/*.tsx,apps/**/src/**/*.ts,apps/**/src/**/*.tsx"
---

# TypeScript & React Component Rules

- Use functional components with explicit, named prop interfaces (`export interface ComponentNameProps`).
- Never use `any`; use `unknown` and narrow types safely.
- Style components using the project's approved design-system tokens (e.g., MUI `sx` prop or theme variables). Do not use raw hex colors or inline `style={{}}` objects.
- Keep components accessible: provide explicit `aria-label` or visible `<label>` associations for all interactive controls.
```

### `.github/instructions/test.instructions.md`
```markdown
---
applyTo: "**/*.spec.ts,**/*.spec.tsx,**/*.test.ts,**/*.test.tsx"
---

# Testing Rules (TDD & React Testing Library)

- Colocate test files next to the component (`ComponentName.spec.tsx`).
- Follow TDD: write failing tests for the acceptance criteria before implementing the component.
- Test user-visible behavior, not internal implementation details.
- Query elements by accessible roles first (`getByRole`, `getByLabelText`, `getByText`). Avoid `getByTestId` unless no semantic role exists.
- Cover at minimum: default render, user interaction/callback, and edge/invalid states.
```

---

## 4. Agent Skill (`.github/skills/new-react-component/`)

Only the YAML frontmatter (`name` and `description`) loads at startup. The body loads **only** when you ask the agent to create a React component.

### `.github/skills/new-react-component/SKILL.md`
```markdown
---
name: new-react-component
description: >-
  Scaffold a new reusable React component with TypeScript props, theme-aligned
  styling, and colocated Jest/React Testing Library tests. Use when creating a
  new UI component, filter, modal, or widget.
compatibility: Requires Node 20+, pnpm, React 18+, TypeScript, Jest/RTL
metadata:
  owner: frontend-team
  version: "1.0"
---

# Scaffold a Reusable React Component

## When to use
- Creating a new UI component in `src/components/` or `libs/shared-ui/`.
- Do NOT use for pure utility functions, API routes, or backend services.

## Before editing
1. Check existing components in the target folder to match naming and export conventions.
2. Confirm the component's props contract (`value`, `onChange`, optional states).

## Workflow (TDD First)
1. Create `ComponentName.spec.tsx` with failing tests covering:
   - Default/empty state rendering.
   - User interaction triggering `onChange` / callbacks with expected arguments.
   - Disabled or invalid state handling.
2. Create `ComponentName.tsx` with a named `export interface ComponentNameProps`.
3. Implement styling using only approved theme tokens (no hardcoded hex values).
4. Export the component from the folder's `index.ts` barrel file if one exists.

## Verify
Run `pnpm nx test <project>` and then run `scripts/verify-component.sh <path-to-component>`.

## Output
Summarize:
- Files created/modified.
- Test cases written and their pass/fail output.
- Any open questions or edge cases for human review.
```

### `.github/skills/new-react-component/scripts/verify-component.sh`
```bash
#!/usr/bin/env bash
set -euo pipefail

TARGET_PATH="${1:-src}"

echo "1. Checking TypeScript types..."
pnpm tsc --noEmit

echo "2. Running ESLint on ${TARGET_PATH}..."
pnpm eslint "${TARGET_PATH}"

echo "3. Running unit tests..."
pnpm test -- --watchAll=false "${TARGET_PATH}"

echo "All component verification checks passed."
```

---

## 5. Deterministic Hooks (`.claude/settings.json`)

Hooks run automatically in the shell (consuming **zero** prompt tokens unless they block an action or report an error).

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "jq -r '.tool_input.command' | grep -qE 'rm -rf|git push --force' && echo 'Blocked dangerous command by policy hook.' >&2 && exit 2 || exit 0"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "jq -r '.tool_input.file_path' | xargs -I {} sh -c 'case \"{}\" in *.ts|*.tsx|*.js|*.jsx) pnpm prettier --write \"{}\" >/dev/null 2>&1 ;; esac'"
          }
        ]
      }
    ]
  }
}
```

---

## 6. Quick-Start Practice Checklist

1. **Copy the files** into a test React repo and commit them to a branch.
2. **Test Discovery:** Start a fresh agent session and prompt:
   > *"Create a `StatusFilter` dropdown component with options `ALL`, `PENDING`, `SHIPPED`, and `CANCELLED`."*
3. **Verify First-Prompt Quality:** Check whether the agent automatically:
   * Activated `new-react-component/SKILL.md`.
   * Wrote `StatusFilter.spec.tsx` using `getByRole`.
   * Used a named `StatusFilterProps` interface and controlled `value`/`onChange` props.
   * Auto-formatted the file via the `PostToolUse` hook and ran `pnpm` tests.
4. **Iterate:** If the agent makes any mistake twice, tighten a rule in `AGENTS.md`, refine a step in `SKILL.md`, or add a check to `verify-component.sh`.