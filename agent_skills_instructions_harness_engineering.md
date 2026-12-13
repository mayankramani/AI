# Agent Skills, Instructions & Harness Engineering

This document is an end-to-end, beginner-to-expert architectural guide to **Agent Skills**, **Instruction Files**, and **Harness Engineering** for AI-assisted software development. It explains how coding agents move from unpredictable direct prompting to deterministic, team-wide, high-accuracy software engineering across **TDD**, **SDD (Spec-Driven Development)**, and **AI-Native SDLC**.

> **The Core Formula:** $\text{Coding Agent} = \text{Model (Reasoning)} + \text{Harness (Control, Tools, Context, Memory, Verification)}$

---

## 1. High-Level Architecture: The Coding Agent Harness

A Large Language Model (LLM) on its own is stateless and can only predict text. A **Harness** wraps the model with file loading, tool execution, sandboxing, memory, verification loops, and sub-agent orchestration.

```mermaid
flowchart TB
    %% Styling
    classDef user fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000
    classDef guide fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px,color:#000
    classDef model fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#000
    classDef harness fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,color:#000
    classDef sensor fill:#ffebee,stroke:#b71c1c,stroke-width:2px,color:#000
    classDef state fill:#e8eaf6,stroke:#1a237e,stroke-width:2px,color:#000

    User["Developer Prompt / Story<br/>(e.g., Add status filter to GET /orders)"]:::user

    subgraph Guides["Feedforward Guides (Loaded Before Acting)"]
        House["House Rules (Always On)<br/>AGENTS.md / CLAUDE.md / copilot-instructions.md"]:::guide
        Scoped["Path-Scoped Rules (By File Glob)<br/>*.instructions.md / Nested AGENTS.md"]:::guide
        Skills["Agent Skills (Progressive Disclosure)<br/>SKILL.md + references/ + scripts/ + assets/"]:::guide
    end

    subgraph CoreLoop["Harness Execution Loop (Inner & Outer)"]
        Context["Context Assembler & Compactor<br/>(200k Token Window Management)"]:::harness
        LLM["LLM Reasoning Engine<br/>(Plan Next Small Step)"]:::model
        Policy["Policy & Sandbox Gate<br/>(Permissions, Hooks, Allowed Tools)"]:::harness
        Tools["Tools & MCP Servers<br/>(Read, Edit, Shell, Git, Jira/DB)"]:::harness
    end

    subgraph Sensors["Feedback Sensors (Run After Acting)"]
        CompSensors["Computational Sensors (Fast, Deterministic)<br/>TypeScript, ESLint, Unit/Contract Tests, ArchUnit"]:::sensor
        InfSensors["Inferential Sensors (Semantic Judgment)<br/>Review Sub-Agent, /code-review Skill, LLM Judge"]:::sensor
    end

    subgraph Memory["Durable State & Delegation"]
        Artifacts["Task Memory on Disk<br/>plan.md · progress.md · checkpoint.md"]:::state
        SubAgents["Specialist Sub-Agents<br/>Explorer · API Worker · Test Worker · Reviewer"]:::state
    end

    User --> Context
    House & Scoped & Skills --> Context
    Artifacts <--> Context
    Context --> LLM
    LLM --> Policy
    Policy -->|Allowed| Tools
    Policy -.->|Denied -> Observation| Context
    Tools --> CompSensors
    CompSensors --> InfSensors
    InfSensors -->|Fail within budget -> Return Evidence| Context
    InfSensors -->|Pass| Handoff["Verified Handoff<br/>(Diff + Test Output + Evidence)"]:::guide
    InfSensors -->|Blocked / Budget Exhausted| Checkpoint["Escalate to Human<br/>(Save Checkpoint)"]:::state
    LLM -.->|Delegate| SubAgents
    SubAgents -.->|Short Summary| Context
```

---

## 2. What Is an Agent Skill & How Does It Improve Code Development?

### Definition
An **Agent Skill** is a modular, version-controlled folder containing a `SKILL.md` file (and optional scripts, references, and templates) that teaches an AI agent **how to execute a specific, repeatable workflow** to your team's exact standards.

### Why Skills Exist (The Problem They Solve)
Without skills, an AI coding agent relies on its generic pre-training and whatever files it happens to open. This causes three major failure modes in software engineering:
1. **Rediscovery Tax:** The agent wastes turns and tokens figuring out your package manager, folder structure, and test commands on every session.
2. **Legacy Pattern Copying:** If the agent opens an old, poorly written file as a reference, it will faithfully replicate legacy anti-patterns.
3. **Invisible Domain Traps:** Critical engineering rules (e.g., *"filter before pagination"*, *"never lock inventory on add-to-cart"*, *"use our standard 400 error envelope"*) are rarely obvious from reading a single file.

### How Skills Improve AI Code Development
* **Encodes Senior Engineering Judgment:** Captures edge cases, decision trees, and architectural constraints once, so every developer (and agent) benefits.
* **Reduces Tool Confusion:** Instead of registering 50+ custom tools/MCP endpoints that bloat the context window, a skill teaches the agent how to use its existing file and shell tools with bundled scripts.
* **Composable & Shareable:** Multiple skills can activate together (e.g., `order-api-change` + `security-review`) and are versioned in Git just like application code.

---

## 3. Direct Prompting vs. Full Skill & Harness Setup

To see the practical difference, consider a single running task used throughout this guide:

> **Running Task:** *"Add an optional `status` filter to `GET /orders`. If omitted, keep results and pagination unchanged. If valid, filter **before** pagination. If invalid, return the API's standard validation error."*

| Workflow Stage | 1. Direct Prompting (No Setup) | 2. With `AGENTS.md` Only | 3. Full Setup (`AGENTS.md` + `SKILL.md` + Sensors) |
| :--- | :--- | :--- | :--- |
| **1. Read Request** | Sees only built-in prompt + your 1-line request. Knows nothing about stack or rules. | Loads house rules automatically (`pnpm`, Nx, layering boundaries). | Loads house rules + matches `order-api-change` skill from the catalog. |
| **2. Explore Repo** | Greps broadly; wastes turns discovering conventions. | Goes directly to `src/orders/api` and `src/orders/repository`. | Reads only `references/orders-contract.md` linked by the skill. |
| **3. Choose Approach** | Copies nearest handler—which happens to be legacy code querying the DB directly. | Validates in HTTP handler; passes typed filter to repository. | Follows recipe step 1: maps omitted, valid, and invalid cases first. |
| **4. Edit Code** | **Bug:** Filters *after* pagination (page 1 returns short). | Correct layers, but pagination trap can still slip in. | Applies filter *before* pagination (recipe step 3) and preserves default sort. |
| **5. Verify** | Guesses `npm test` (fails); runs slow full suite; misses edge cases. | Runs `pnpm nx test orders` (fast and correct). | Runs affected tests + bundled `scripts/verify-order-api.sh`; auto-fixes failures. |
| **6. Handoff** | Happy path works; human review catches 3 bugs (layering, pagination, validation). | Right structure; review catches 1 edge-case bug. | Hands off diff + 4 contract test cases + command output. Review focuses on design. |

**Takeaway:** Direct prompting is fine for one-off throwaway scripts. For production codebases, a full skill and harness setup eliminates guesswork and shifts quality left.

---

## 4. "Rules of the House" vs. "Recipe of Project Features"

A common mistake is dumping every procedure into `AGENTS.md` or `CLAUDE.md`. This bloats the context window on every single prompt. Separate **always-on rules** from **on-demand recipes** and **hard enforcement**.

| Dimension | `AGENTS.md` / `CLAUDE.md` ("Rules of the House") | `SKILL.md` ("Recipe of Project Features") | Automated Checks / Hooks ("The Building Inspector") |
| :--- | :--- | :--- | :--- |
| **Analogy** | Note on the fridge: *"Shoes off, recycling here, ask before moving walls."* | Recipe card in the drawer: *"How to bake sourdough—only read when baking."* | Building code inspector: *"Work cannot pass if wiring fails safety check."* |
| **Scope** | Whole repository (or a specific subfolder). | One repeatable feature/task type. | Hard invariants that must **never** be violated. |
| **When Loaded** | **Every session**, automatically. | **On demand**, only when the task matches. | **Automatically** on edit, pre-commit, or CI. |
| **Size Budget** | **Short & concise** (every line costs tokens on every turn). | **Detailed** (can link to scripts, docs, and templates on disk). | Deterministic code (0 prompt tokens until a failure occurs). |
| **Examples** | *"Use pnpm. HTTP validates; repos query. Ask before changing public APIs."* | *"How to add an endpoint filter"*, *"How to scaffold a React component"*, *"How to write a DB migration."* | Prettier formatting, TypeScript compiler, ESLint, ArchUnit / dependency-cruiser. |

> **Golden Rule:** Instructions are *advice*; automated checks are *enforcement*. If a rule must never be broken (e.g., *"UI must never import from the server package"*), put it in a linter/hook/CI check, not just Markdown.

---

## 5. File Comparison: `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `*.instructions.md` & `*.agent.md`

All of these are plain Markdown files. What makes them special is **where they live** and **which tool recognizes the exact filename**.

### The 7-Layer Context Stack

```mermaid
flowchart TD
    L1["L1: Host & Org Policy (Sandbox, Permissions, Managed Settings) — ALWAYS ENFORCED"]
    L2["L2: Personal Instructions (~/.claude/CLAUDE.md, ~/.codex/AGENTS.md) — ALWAYS FOR YOU"]
    L3["L3: Repository House Rules (AGENTS.md, CLAUDE.md, .github/copilot-instructions.md) — ALWAYS THIS REPO"]
    L4["L4: Path-Scoped Rules (.github/instructions/*.instructions.md, Nested AGENTS.md) — BY FILE GLOB"]
    L5["L5: Custom Agent Role (.github/agents/*.agent.md, .claude/agents/*.md) — WHEN DELEGATED"]
    L6["L6: Agent Skills (skills/<name>/SKILL.md + references/scripts) — ON TASK MATCH"]
    L7["L7: Current Task & Tool Observations (Prompt, Files Read, Test Output) — EVERY TURN"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7
```

### Side-by-Side Comparison Matrix

| File / Pattern | Tool Ecosystem | When It Loads | Best Used For |
| :--- | :--- | :--- | :--- |
| **`README.md`** | Universal (Humans) | Only if the agent explicitly opens it. | Project overview, local setup, human onboarding. |
| **`AGENTS.md`** | Open standard (Codex, Copilot, Cursor, etc.) | Session start. Walks from global $\rightarrow$ repo root $\rightarrow$ working dir (`AGENTS.override.md` takes precedence). | Canonical, tool-agnostic house rules: commands, architecture boundaries, safety rules. |
| **`CLAUDE.md`** | Claude Code | Session start (managed, user `~/.claude/CLAUDE.md`, project root, and subfolders when touched). | Claude-specific house rules. **Pro Tip:** Put `@AGENTS.md` inside `CLAUDE.md` to share one canonical source without duplication. |
| **`.github/copilot-instructions.md`** | GitHub Copilot | Session start on supported Copilot surfaces. | Repository-wide conventions for Copilot users. |
| **`.cursorrules` / `.cursor/rules/*.mdc`** | Cursor | Session start or glob match. | Cursor-specific repo and path rules. |
| **`*.instructions.md`** | GitHub Copilot (`.github/instructions/`) | Automatically when editing files matching the `applyTo` YAML glob (e.g., `**/*.test.ts`). | Room-specific rules (e.g., React component rules, Jest testing rules, Terraform/Bicep rules). |
| **`*.agent.md`** | VS Code Copilot (`.github/agents/`) / Claude (`.claude/agents/`) | Only when that specialist persona is selected or delegated to. | Job description for a specialist: role, restricted tools (e.g., read-only reviewer), and handoff behavior. |
| **`SKILL.md`** | Universal Agent Skills Spec (`skills/<name>/SKILL.md`) | Frontmatter at startup; body only when task matches or explicitly invoked. | Repeatable multi-step recipes, edge cases, verification scripts, and templates. |

> **Warning on Exact Filenames:** Naming a file `agent.md`, `instruction.md`, or `clude.md` makes it ordinary Markdown. No tool will auto-load it. Always use the exact documented paths and names.

### Scenario Walkthrough: Which Files Load?
* **Scenario A: Editing `src/orders/api/list-orders.ts` to add a filter**
  * Loads: `AGENTS.md` (House rules) + `api.instructions.md` (Path glob `src/**/api/**`) + `order-api-change/SKILL.md` (Task match).
* **Scenario B: Editing `src/orders/api/list-orders.test.ts`**
  * Loads: `AGENTS.md` + `api.instructions.md` + `test.instructions.md` (Path glob `**/*.test.ts`).
* **Scenario C: Editing `docs/orders.md`**
  * Loads: `AGENTS.md` only. No code path rules or API skills activate, keeping context clean.
* **Scenario D: Delegating PR review to a Reviewer Agent**
  * Loads: `AGENTS.md` + `review-story.agent.md` (with read-only tools) + `security-review/SKILL.md` (if security-sensitive).

---

## 6. Anatomy & Layers of a `SKILL.md` File

A skill is a self-contained directory. Only `SKILL.md` is required; the supporting folders enable deep, zero-bloat execution.

### Directory Layout (The 3 Layers)

```text
order-api-change/
├── SKILL.md                      # Layer 1 (Frontmatter) + Layer 2 (Markdown Body)
├── references/
│   └── orders-contract.md        # Layer 3: Deep docs read only when a step points to them
├── scripts/
│   └── verify-order-api.sh       # Layer 3: Executable check; only stdout/stderr enters context
└── assets/
    └── acceptance-checklist.md   # Layer 3: Templates, fixtures, or checklists
```

### Complete `SKILL.md` Example

```markdown
---
name: order-api-change
description: >-
  Update or review order list endpoints. Use for query filters,
  pagination changes, validation, and backward compatibility.
license: Proprietary
compatibility: Requires Node 22, pnpm, and Nx
metadata:
  owner: orders-team
  version: "1.2"
---

# Change an order list endpoint
Keep existing callers working while adding filters or paging rules.

## When to use
- New or changed query parameters on order list endpoints.
- Not for order creation or payment flows.

## Before editing
Read the route, repository query, and existing tests.
For paging rules see [the contract](references/orders-contract.md).

## Workflow
1. Record behavior for omitted, supported, and invalid values.
2. Validate at the HTTP boundary; pass typed input to the query.
3. Apply the filter before pagination. Keep default ordering.
4. Add focused tests using the existing test setup.

## Decisions and edge cases
- Unknown status: use the standard 400 error envelope.
- Multiple statuses: ask before changing the contract.

## Verify
Run `pnpm nx test orders`.
Then run [the bundled check](scripts/verify-order-api.sh).

## Output
Report the cases checked, the diff, and remaining risk.
Use [the checklist](assets/acceptance-checklist.md).
```

### Frontmatter Specification Rules

| Field | Required | Validation Rule | Why It Matters |
| :--- | :--- | :--- | :--- |
| **`name`** | Yes | 1–64 chars: lowercase letters, digits, hyphens. No leading, trailing, or double hyphens (`--`). **Must match folder name.** | Stable ID for invocation, sharing, and versioning. |
| **`description`** | Yes | 1–1,024 chars. Must state **what it does** *and* **when to use it** with real task keywords. | The *only* text the agent sees during discovery. Vague descriptions cause missed or false activations. |
| **`license`** | No | License identifier or file. | Clarifies reuse across teams/orgs. |
| **`compatibility`** | No | Up to 500 chars of environment/tool requirements. | Prevents the agent from attempting steps in an unsupported environment. |
| **`metadata`** | No | String key-value map (`owner`, `version`). | Governance, code review ownership, and auditing. |
| **`allowed-tools`** | No | Experimental space-separated list. | Pre-approves tools on supporting hosts (host policy still overrides). |

---

## 7. How Skills Enable Progressive Disclosure

**Progressive Disclosure** means showing the agent a lightweight index first, and revealing full instructions and supporting files **only when needed**. This prevents **Context Rot** (degraded reasoning when a context window is stuffed with irrelevant instructions).

### The 3-Phase Loading Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Harness as Agent Harness
    participant LLM as Agent Model
    participant Disk as Skill Directory (Disk)

    Note over Harness, Disk: Phase 1: DISCOVER (Session Start)
    Harness->>Disk: Scan all skills/*/SKILL.md frontmatter
    Disk-->>Harness: Return names + descriptions (~100 tokens/skill)
    Harness->>LLM: Inject lightweight Skill Catalog

    Note over User, LLM: Phase 2: ACTIVATE (On Task Match)
    User->>LLM: "Add a status filter to GET /orders"
    LLM->>Harness: Match found: `order-api-change`
    Harness->>Disk: Read order-api-change/SKILL.md body
    Disk-->>LLM: Inject recipe (~3,000 tokens); all other 49 skills stay on disk

    Note over LLM, Disk: Phase 3: EXECUTE (Just-In-Time Resources)
    LLM->>Harness: Step requires paging rules & verification
    Harness->>Disk: Read references/orders-contract.md
    Harness->>Disk: Execute scripts/verify-order-api.sh
    Disk-->>LLM: Return only script stdout/stderr as evidence
```

### Token Math: Eager Loading vs. Progressive Disclosure

Suppose a repository has $N = 50$ installed skills, each with $M = 100$ metadata tokens and $B = 3,000$ body tokens, and a task needs $K = 1$ skill plus $R = 1,500$ tokens of supporting references:

* **Eager Loading (Everything Up Front):**
  $$\text{Tokens}_{\text{eager}} = N \times (M + B) = 50 \times (100 + 3,000) = 155,000 \text{ tokens}$$
  *(Consumes $77.5\%$ of a $200\text{k}$ context window before reading a single line of application code!)*

* **Progressive Disclosure:**
  $$\text{Tokens}_{\text{progressive}} = (N \times M) + (K \times B) + R = (50 \times 100) + (1 \times 3,000) + 1,500 = 9,500 \text{ tokens}$$
  *(Consumes only $4.75\%$ of a $200\text{k}$ context window—a **$93.9\%$ token reduction**, leaving $>190\text{k}$ tokens free for actual source code and reasoning.)*

---

## 8. Harness Engineering: Loops, Control, Context & Memory

### 1. The Inner Loop: Plan $\rightarrow$ Act $\rightarrow$ Observe $\rightarrow$ Verify

```mermaid
flowchart LR
    Task["Task + Context"] --> Plan["Plan<br/>(Next Small Step)"]
    Plan --> Act["Act & Observe<br/>(Tools + Policy Gate)"]
    Act --> Verify["Verify<br/>(Tests, Lint, Review)"]
    Verify -->|Pass| Handoff["Handoff<br/>(Diff + Evidence)"]
    Verify -->|Fail within Retry Budget<br/>Return Compacted Evidence| Plan
    Verify -->|Blocked or<br/>Budget Exhausted| Checkpoint["Checkpoint<br/>(Save State & Escalate)"]
```

* **Policy Gate:** If the model proposes `git push --force` or a blocked network call, the harness denies it and returns the denial as an observation so the model can adapt.
* **Retry Budget:** Prevents infinite loops. If tests fail 3 times in a row, the harness stops, writes `checkpoint.md`, and escalates to a human with all evidence.

### 2. Guides vs. Sensors (Birgitta Böckeler's Harness Model)

Effective harnesses combine **Feedforward Guides** (steering *before* the agent acts) with **Feedback Sensors** (verifying *after* the agent acts), across both **Computational** (CPU/deterministic) and **Inferential** (LLM/semantic) dimensions:

| Direction | Computational (Fast, Deterministic, CPU) | Inferential (Semantic, Slower, LLM) |
| :--- | :--- | :--- |
| **Guide (Before Acting)** | Language Servers (LSP), project generators, codemods (OpenRewrite), bootstrap scripts. | `AGENTS.md`, `SKILL.md`, feature specs, architecture decision records (ADRs). |
| **Sensor (After Acting)** | Unit/integration tests, TypeScript/mypy, ESLint, ArchUnit, dependency-cruiser. | Review sub-agents, `/code-review` skills, LLM-as-a-judge checks. |

> **Why You Need Both:** Feedback-only agents repeat the same mistakes over and over. Feedforward-only agents never know if they actually followed the instructions.

### 3. Context & Memory Architecture
Because LLMs are stateless, anything that must survive a long session or compaction must be externalized:
1. **Working Context (This Turn):** System prompt, concise `AGENTS.md`, active skill, relevant source files, and *summarized* errors (never dump a 45k-token raw test log when a 1k-token failing assertion suffices).
2. **Task State (This Task):** Saved on disk as `plan.md`, `progress.md`, and `checkpoint.md`. Enables the **Outer Loop (Ralph Pattern)**: restarting the agent with a fresh, unpolluted context window that resumes directly from saved artifacts.
3. **Project Memory (Across Tasks):** Checked-in `AGENTS.md`, `SKILL.md` library, and ADRs. When a failure happens twice, promote the fix into a guide or a sensor.

---

## 9. `CLAUDE.md` vs. Skills vs. Subagents vs. Hooks

These four primitives are often confused because they all shape agent behavior. They operate at completely different layers of the harness:

| Primitive | What It Is | Execution Model | Context Window | Best Used For |
| :--- | :--- | :--- | :--- | :--- |
| **`CLAUDE.md` / `AGENTS.md`** | Always-on project rules. | Loaded automatically at session start. | Shared with main agent (always consumes tokens). | Build/test commands, repo layout, global conventions, safety boundaries. |
| **Skills (`SKILL.md`)** | On-demand procedural recipes. | Progressive disclosure (activated by task match or `/skill-name`). | Loaded into main agent *only* when active. | Repeatable feature workflows, scaffolding, migrations, PR checklists. |
| **Subagents (`*.agent.md`)** | Isolated specialist helpers. | Delegated by parent agent with a focused brief & restricted tools. | **Separate, fresh context window** (returns only a short summary). | Parallel repo exploration, isolated test writing, independent read-only code review. |
| **Hooks** | Deterministic lifecycle scripts. | Triggered automatically by harness events (e.g., `PreToolUse`, `PostToolUse`, `Stop`). | **Zero context tokens** (runs in shell; only blocks/errors enter context). | Auto-formatting (Prettier), blocking dangerous commands (`rm -rf`), running fast unit tests on every edit. |

### How Sub-Agents Divide a Large Task

```mermaid
flowchart TD
    Parent["Parent Agent<br/>(Owns Goal, Plan & Integration)"]
    Parent --> ExA["Explorer A (Read-Only)<br/>Map API & Repo"]
    Parent --> ExB["Explorer B (Read-Only)<br/>Map UI Filter"]
    Parent --> ExC["Explorer C (Read-Only)<br/>Map Test Fixtures"]
    ExA & ExB & ExC --> Gate["Contract Gate<br/>(Parent + Human Approve API Contract)"]
    Gate --> W1["API Worker<br/>Owns src/orders/**"]
    Gate --> W2["UI Worker<br/>Owns apps/web/orders/**"]
    Gate --> W3["Test Worker<br/>Owns tests/orders/**"]
    W1 & W2 & W3 --> Verify["Parent Integrates & Runs Affected Tests"]
    Verify --> Review["Review Sub-Agent (Fresh Read-Only Context)<br/>Compares Git Diff vs. Plan"]
```

* **Delegate when:** Discovery can run in parallel, workers own non-overlapping directories behind an approved contract, or a reviewer needs a fresh, unbiased context.
* **Stay with one agent when:** The change is small, tightly coupled, or the contract is still unsettled.

---

## 10. Real-World Case Study: Enterprise React/Nx Monorepo

Adapted from a real enterprise monorepo using `pnpm`, `Nx`, React, and Micro-Frontends, here is how all layers work together on a single Jira story:

1. **House Rules (`.github/copilot-instructions.md`):** Declares `pnpm` + `Nx`, micro-frontend federation boundaries, shared module aliases, and `pnpm nx test <project>`.
2. **Scoped Rules (`.github/instructions/`):**
   * `ts-react.instructions.md` (`applyTo: "apps/**/src/**/*.ts[x]"`) $\rightarrow$ Requires named TypeScript interfaces for props.
   * `test.instructions.md` (`applyTo: "**/*.spec.ts[x]"`) $\rightarrow$ Requires user-visible behavior testing and accessible role queries.
3. **Component Skill (`.github/skills/new-react-component/SKILL.md`):** Activates when scaffolding a component; specifies folder layout, MUI styling, colocated Jest/RTL tests, and verification.
4. **Story Handoff Agents (`.github/agents/`):**
   * `discover-story.agent.md` $\rightarrow$ Reads ticket, explores code, proposes approach.
   * `plan-story.agent.md` $\rightarrow$ Writes durable `agent_artifacts/plan_<story-id>.md`.
   * `implement-story.agent.md` $\rightarrow$ Executes plan steps in order, checking off completed items.
   * `review-story.agent.md` & `test-analyzer.agent.md` $\rightarrow$ Read-only review comparing Git diff against the plan and test rules.

---

## 11. Team Consistency & Impact on TDD, SDD, and AI-Native SDLC

Fast AI coding is not about typing speed—it is about **how little the agent (or engineer) has to guess**.

### Same Story, Three Engineers: Without vs. With a Shared Harness

| Decision | Without Shared Harness (Junior / Senior / Expert) | With Shared Harness (All Three Engineers) |
| :--- | :--- | :--- |
| **Package Manager** | `npm` (guessed) / `pnpm` / `pnpm + Nx` | `pnpm nx affected` (`AGENTS.md`) |
| **Query Location** | Inside HTTP handler / Repository / New generic builder | Repository layer (enforced by dependency check) |
| **Input Validation** | None / Hand-written `if/else` / Shared schema | Boundary schema (`SKILL.md` step 2) |
| **Filter vs. Pagination** | After paging (bug) / Before paging / Before paging | Before paging (`SKILL.md` step 3) |
| **Tests** | 1 happy-path test / Integration test / Property tests | 4 contract cases (`SKILL.md` workflow) |
| **Handoff Evidence** | *"Works locally"* / PR notes / ADR + benchmark | Diff + 4 cases + command output (`SKILL.md` output) |

### Aligning with TDD, SDD, and AI-Native SDLC
* **SDD (Spec-Driven Development):** `discover-story` and `plan-story` produce a durable, versioned spec (`plan.md`) *before* a single line of code is written. This prevents agents from hallucinating requirements.
* **TDD (Test-Driven Development):** Skills instruct the agent to write failing contract/unit tests first. Hooks and the Harness Loop automatically run the test suite and feed failures back to the agent until all tests pass.
* **AI-Native SDLC:** Quality gates shift left:
  * *While editing:* Types, lint, focused tests, quick review skill.
  * *In CI:* Integration tests, structural fitness checks, broader architecture review.
  * *Human Review:* Shifts from catching formatting/layering bugs to evaluating **intent, trade-offs, and over-engineering**.

### Measuring Harness Impact
Track these metrics before and after introducing skills and harness controls:
1. **First-Pass Check Rate:** % of agent PRs that pass CI/lint/tests on the first run.
2. **Review Rework Cycles:** Number of human review rounds needed before merge.
3. **Time to Accepted Change:** End-to-end lead time from story to merged PR.
4. **False Activation Rate:** Ensuring skills do *not* trigger on unrelated tasks.

---

## 12. Self-Check Quiz (Test Your Understanding)

1. **Which file loads automatically at the start of every session?**
   * *Answer:* `AGENTS.md` / `CLAUDE.md` (House rules are always on; `SKILL.md` bodies and references load only on demand).
2. **What does an agent see about a skill before activating it?**
   * *Answer:* Only its YAML `name` and `description` (~100 tokens).
3. **UI code must never import from the server package. Where should this live?**
   * *Answer:* An automated check (Hook / Linter / CI structural test). Instructions are advice; sensors enforce invariants.
4. **Will a file named `instruction.md` at the repo root auto-load in Copilot?**
   * *Answer:* No. Tools only load documented filenames and paths (e.g., `.github/copilot-instructions.md` or `.github/instructions/*.instructions.md`).
5. **A test fails inside the loop and the retry budget is not exhausted. What should the harness do?**
   * *Answer:* Compact the failure evidence, return it to the Plan step, and retry. If the budget is exhausted, save `checkpoint.md` and escalate to a human.
6. **What is the primary benefit of sub-agents on a large feature?**
   * *Answer:* Isolated, clean context windows and parallel execution on non-overlapping files behind an agreed contract.

---

## 13. References & Further Reading
* **Agent Skills Specification:** `https://agentskills.io/specification`
* **Birgitta Böckeler (Martin Fowler):** *Harness engineering for coding agent users*
* **LangChain:** *Using skills with Deep Agents*
* **Claude Code Documentation:** *Memory (`CLAUDE.md`), Sub-agents, and Hooks*
* **OpenAI Codex / GitHub Copilot / VS Code:** *`AGENTS.md`, Repository Instructions, and Custom Agents*