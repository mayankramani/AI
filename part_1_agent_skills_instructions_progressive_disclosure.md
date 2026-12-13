# Part 1: Agent Skills, Instruction Files & Progressive Disclosure

> **Who is this guide for?** First-time learners who want to understand how AI coding agents (Claude Code, GitHub Copilot, Codex, Cursor) read project files to write accurate, consistent code on the very first prompt.

---

## 1. What Is an Agent Skill & Why Does It Matter?

An **Agent Skill** is a reusable, version-controlled folder containing a `SKILL.md` file (plus optional scripts, reference docs, and templates) that teaches an AI agent **how to perform one specific, repeatable task** the exact way your team does it.

### The Beginner Mental Model: The New Contractor
Imagine hiring a skilled contractor on day one to renovate your house:
* **The AI Model** is the contractor—smart and capable, but completely new to your house.
* **`AGENTS.md` / `CLAUDE.md`** is the **note on the fridge** (*"Shoes off, recycling goes here, ask before knocking down walls"*).
* **`SKILL.md`** is a **recipe card in the kitchen drawer**—the contractor only pulls it out when asked to cook that specific dish.

### How Skills Improve AI Code Development
Without skills, an AI coding agent has to guess your team's conventions by scanning random files. With skills:
1. **Zero Rediscovery:** The agent doesn't waste turns guessing your package manager (`pnpm` vs `npm`), styling library (MUI vs Tailwind), or test runner (Jest vs Vitest).
2. **No Legacy Pattern Copying:** If your repo has old messy code next to new clean code, a skill ensures the agent follows the *new standard*, not the old file it happened to open.
3. **First-Prompt Accuracy:** Because styling, props, accessibility, and tests are baked into the recipe, you get production-ready code on the first prompt with minimal manual editing.

---

## 2. "Rules of the House" vs. "Recipe of Project Features"

A common beginner mistake is putting *everything* into `AGENTS.md` or `CLAUDE.md`. That slows the AI down and wastes its memory (context window). Instead, separate **always-on rules** from **on-demand recipes** and **automated checks**.

| Dimension | `AGENTS.md` / `CLAUDE.md` (Rules of the House) | `SKILL.md` (Recipe of Project Features) | Automated Checks / Hooks (Building Inspector) |
| :--- | :--- | :--- | :--- |
| **Scope** | The entire repository. | One specific, repeatable feature or workflow. | Hard rules that must **never** be broken. |
| **When It Loads** | **Always on** (every single prompt/session). | **On demand** (only when your prompt matches the skill). | **Automatically** on file save, pre-commit, or CI. |
| **Size** | **Short & concise** (every line costs tokens on every turn). | **Detailed** (can link to scripts, docs, and templates). | Deterministic code (0 prompt tokens until an error occurs). |
| **React Example** | *"Use `pnpm` and `Nx`. Use TypeScript strict mode. Never import server code into UI components."* | *"How to scaffold a new React component with MUI `sx` styling, named Props interface, and Jest/RTL tests."* | Prettier auto-format, ESLint, TypeScript `tsc`, dependency-cruiser. |

> **Key Rule:** Markdown instructions are *advice*; automated checks are *enforcement*.

---

## 3. Direct Prompting vs. Full Skill & Instruction Setup

Let's compare what happens when you give an AI the exact same prompt in a React project:
> **Prompt:** *"Create a `StatusFilter` dropdown component for the Orders page."*

| Step | Direct Prompting (No Setup) | With `AGENTS.md` Only | Full Setup (`AGENTS.md` + `SKILL.md` + Scoped Rules) |
| :--- | :--- | :--- | :--- |
| **1. Styling** | Guesses inline CSS or Tailwind, clashing with your app's MUI theme. | Knows the app uses MUI, but might use deprecated `makeStyles`. | Uses your exact MUI `sx` tokens and design-system spacing from `SKILL.md`. |
| **2. TypeScript** | Uses `any` or inline prop types. | Uses TypeScript, but inconsistent naming. | Creates a named `export interface StatusFilterProps` as required by `ts-react.instructions.md`. |
| **3. Component Interaction** | Fetches data directly inside the dropdown (tight coupling). | Keeps it mostly clean, but misses your custom state hook. | Accepts controlled `value` and `onChange` props, integrating cleanly with the parent Orders container. |
| **4. Testing (TDD)** | Writes no tests, or uses fragile CSS class selectors. | Writes basic tests, maybe with `npm test` (fails on `pnpm`). | Writes colocated `StatusFilter.spec.tsx` using accessible `getByRole('combobox')` queries and runs `pnpm nx test orders`. |
| **5. Manual Edits Needed** | **High** (you rewrite CSS, types, and tests). | **Medium** (you fix edge cases and test style). | **Very Low** (ready for PR review on the first prompt). |

---

## 4. Comparing All Instruction Files & How They Layer

All of these are plain Markdown files. What makes them work is **where they live** and **their exact filename**. Tools stack them from most general (always on) to most specific (only for this file or task).

```mermaid
flowchart TD
    L1["L1: Host & Org Policy (Sandbox, Permissions) — Always Enforced"]
    L2["L2: Personal Rules (~/.claude/CLAUDE.md) — Always For You"]
    L3["L3: Repo House Rules (AGENTS.md / CLAUDE.md / copilot-instructions.md) — Always This Repo"]
    L4["L4: Path-Scoped Rules (.github/instructions/*.instructions.md) — By File Glob"]
    L5["L5: Custom Agent Role (.github/agents/*.agent.md) — When Delegated"]
    L6["L6: Agent Skills (skills/<name>/SKILL.md) — On Task Match"]
    L7["L7: Current Prompt & Tool Output — Every Turn"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7
```

### Side-by-Side File Reference

| File Name / Path | Tool Support | When It Loads | Best Used For |
| :--- | :--- | :--- | :--- |
| **`README.md`** | Humans first | Only if the agent manually opens it. | Project overview and human setup instructions. |
| **`AGENTS.md`** | Open standard (Codex, Copilot, Cursor) | Session start (walks from repo root to current folder). | Canonical, tool-agnostic house rules: commands, architecture, safety. |
| **`CLAUDE.md`** | Claude Code | Session start (user, repo root, and subfolders). | Claude house rules. *Tip: Put `@AGENTS.md` inside to avoid duplicating rules.* |
| **`.github/copilot-instructions.md`** | GitHub Copilot | Session start on Copilot surfaces. | Repository-wide conventions for Copilot users. |
| **`*.instructions.md`** | GitHub Copilot (`.github/instructions/`) | Automatically when editing files matching its `applyTo` glob. | Room-specific rules (e.g., `ts-react.instructions.md` for `**/*.tsx`, `test.instructions.md` for `**/*.spec.tsx`). |
| **`*.agent.md`** | VS Code Copilot (`.github/agents/`) / Claude (`.claude/agents/`) | Only when that specialist agent is selected or delegated to. | Specialist persona, restricted tools (e.g., read-only reviewer), and handoffs. |
| **`SKILL.md`** | Universal Agent Skills Spec | Frontmatter at startup; body only when the task matches. | Repeatable multi-step recipes, edge cases, verification scripts, and templates. |

> **Important:** Exact names matter! A file named `agent.md`, `instruction.md`, or `clude.md` is just ordinary Markdown—no tool will auto-load it.

### Scenario Walkthrough (React Monorepo)
* **Editing `apps/orders/src/StatusFilter.tsx`:** Loads `copilot-instructions.md` + `ts-react.instructions.md` + `new-react-component/SKILL.md`.
* **Editing `apps/orders/src/StatusFilter.spec.tsx`:** Loads `copilot-instructions.md` + `ts-react.instructions.md` + `test.instructions.md`.
* **Editing `docs/orders.md`:** Loads `copilot-instructions.md` only (no React or test rules clutter the context).

---

## 5. Anatomy & Layers of a `SKILL.md` File

A skill is a folder with **3 layers**:
1. **Layer 1 (Frontmatter):** YAML metadata at the top of `SKILL.md` (`name` and `description`). Always visible for discovery.
2. **Layer 2 (Markdown Body):** The step-by-step workflow, edge cases, and verification commands inside `SKILL.md`. Loaded only when activated.
3. **Layer 3 (Supporting Folders):** `references/`, `scripts/`, and `assets/` on disk. Loaded or executed *only* when a specific step points to them.

```text
.github/skills/new-react-component/
├── SKILL.md                       # Layer 1 (YAML) + Layer 2 (Recipe Body)
├── references/
│   └── mui-theme-tokens.md        # Layer 3: Read only when styling
├── scripts/
│   └── verify-component.sh        # Layer 3: Run tests + lint; returns stdout only
└── assets/
    └── component-template.tsx     # Layer 3: Boilerplate template
```

### Example `SKILL.md` for a React Component

```markdown
---
name: new-react-component
description: >-
  Scaffold a new reusable React component with TypeScript props, MUI styling,
  and colocated Jest/React Testing Library tests. Use when creating a new UI
  component or widget.
compatibility: Requires Node 22, pnpm, Nx, React 18, MUI v5
metadata:
  owner: frontend-platform
  version: "1.0"
---

# Create a New React Component
Build accessible, theme-aligned React components with colocated tests.

## When to use
- Creating a new UI component under `apps/` or `libs/shared-ui/`.
- Not for pure utility functions or backend API routes.

## Before editing
Read `references/mui-theme-tokens.md` for approved spacing and color tokens.

## Workflow
1. Create `ComponentName.tsx` with a named `export interface ComponentNameProps`.
2. Style using MUI `sx` prop and theme tokens only (no inline CSS or raw hex colors).
3. Keep the component controlled via props (`value`, `onChange`) so parent containers own state.
4. Create colocated `ComponentName.spec.tsx` testing user-visible behavior via `getByRole`.

## Verify
Run `pnpm nx test <project>` and `scripts/verify-component.sh`.

## Output
Report created files, test cases covered, and command output.
```

---

## 6. How Skills Enable Progressive Disclosure

**Progressive Disclosure** means showing the AI a tiny menu first, and revealing the full recipe and tools **only when needed**. This prevents **Context Rot** (where an AI gets confused because its context window is stuffed with irrelevant instructions).

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant Harness as Agent Harness
    participant LLM as AI Model
    participant Disk as Skill Folder (Disk)

    Note over Harness, Disk: Phase 1: DISCOVER (Session Start)
    Harness->>Disk: Read YAML frontmatter of all 50 skills
    Disk-->>Harness: Return names + descriptions (~100 tokens each)
    Harness->>LLM: Inject lightweight Skill Catalog (5,000 tokens)

    Note over Dev, LLM: Phase 2: ACTIVATE (On Task Match)
    Dev->>LLM: "Create a StatusFilter React component"
    LLM->>Harness: Matches `new-react-component`
    Harness->>Disk: Read new-react-component/SKILL.md body
    Disk-->>LLM: Load body (~3,000 tokens). Other 49 skills stay on disk!

    Note over LLM, Disk: Phase 3: EXECUTE (Just-In-Time)
    LLM->>Harness: Step requires theme tokens & verification
    Harness->>Disk: Read references/mui-theme-tokens.md
    Harness->>Disk: Run scripts/verify-component.sh
    Disk-->>LLM: Return only script output as evidence
```

### The Token Math: Why This Matters
Imagine a company repo with $N = 50$ skills, each having $M = 100$ metadata tokens and $B = 3,000$ body tokens. Your task needs $K = 1$ skill and $R = 1,500$ reference tokens:

* **Eager Loading (Dumping everything into `AGENTS.md`):**
  $$\text{Tokens}_{\text{eager}} = 50 \times (100 + 3,000) = 155,000 \text{ tokens}$$
  *(Uses $77.5\%$ of a $200\text{k}$ context window before the AI even reads your React code!)*

* **Progressive Disclosure (Using `SKILL.md`):**
  $$\text{Tokens}_{\text{progressive}} = (50 \times 100) + (1 \times 3,000) + 1,500 = 9,500 \text{ tokens}$$
  *(Uses only $4.75\%$ of the context window—saving **$93.9\%$ of tokens** for your actual code.)*