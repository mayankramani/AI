# Part 2: Harness Engineering, Loop Engineering & Sub-Agents

> **Who is this guide for?** Learners who understand `AGENTS.md` and `SKILL.md` and now want to understand **how the AI actually executes code safely**, fixes its own bugs in a loop, manages memory, and splits big features across sub-agents.

---

## 1. What Is Harness Engineering?

A coding agent is **not** just an LLM.
$$\text{Coding Agent} = \text{Model (Reasoning)} + \text{Harness (Control \& Execution)}$$

The **Model** only reads text and proposes the next step. The **Harness** is the engineering system wrapped around the model that:
* Loads the right instructions and skills.
* Enforces security permissions and sandboxing.
* Executes tools (reading files, editing code, running terminal commands, calling MCP servers).
* Runs automated checks (tests, linters) and feeds errors back into the loop.
* Stops the agent when the job is done, blocked, or out of retries.

---

## 2. The 4 Pillars of a Coding Harness

| Pillar | What It Controls | Why It Matters in Coding |
| :--- | :--- | :--- |
| **1. Context** | What enters the LLM's working window *this turn* (rules, active skill, relevant code, summarized errors). | Prevents **Context Rot**. Offloading a 45k-token raw test log and keeping only the 1k-token failing assertion keeps the AI sharp. |
| **2. Memory** | Durable files written to disk (`plan.md`, `progress.md`, `checkpoint.md`) and repo docs (`AGENTS.md`, ADRs). | LLMs are stateless. Writing plans to disk lets an agent pause, compact its context, or restart fresh without losing track of completed steps. |
| **3. Skills** | On-demand procedural recipes (`SKILL.md`) and bundled scripts. | Gives the agent repeatable team workflows without bloating the context window. |
| **4. Control (Guides & Sensors)** | Sandbox policies, hooks, retry budgets, linters, and test suites. | Turns AI suggestions into verified, safe code. Blocks dangerous actions (like `git push --force`) and enforces quality gates. |

---

## 3. Loop Engineering: How the Agent Codes & Self-Corrects

### The Inner Loop: Plan $\rightarrow$ Act $\rightarrow$ Observe $\rightarrow$ Verify

```mermaid
flowchart LR
    classDef step fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px,color:#000
    classDef gate fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#000
    classDef done fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000
    classDef stop fill:#ffebee,stroke:#b71c1c,stroke-width:2px,color:#000

    Task["Task + Context<br/>(House Rules + Skill)"]:::step --> Plan["1. Plan<br/>(Next Small Step)"]:::step
    Plan --> Act["2. Act & Observe<br/>(Edit Files / Run Tools<br/>via Policy Gate)"]:::gate
    Act --> Verify["3. Verify (Sensors)<br/>(TypeScript, ESLint, Jest)"]:::gate
    Verify -->|All Checks Pass| Handoff["Handoff<br/>(Clean Diff + Test Evidence)"]:::done
    Verify -->|Fail Within Retry Budget<br/>Compact Error & Return Evidence| Plan
    Verify -->|Blocked or<br/>Retry Budget Exhausted| Checkpoint["Checkpoint<br/>(Save State & Escalate to Human)"]:::stop
```

### How It Works Step-by-Step (React Example)
1. **Context Assembly:** Harness loads `AGENTS.md`, `ts-react.instructions.md`, and activates `new-react-component/SKILL.md`.
2. **Plan:** Model writes a 4-step plan and saves it to `plan.md`.
3. **Act & Observe:** Model creates `StatusFilter.tsx` and `StatusFilter.spec.tsx`. (If the model tries to run an unauthorized command, the Policy Gate denies it and returns the denial as an observation).
4. **Verify (Sensor):** Harness runs `pnpm nx test orders`. Suppose 1 test fails because the dropdown didn't announce its accessible label.
5. **Compact & Retry:** Harness compacts the bulky test output down to the exact failing assertion, feeds it back to **Plan**, and the model fixes the `aria-label` in `StatusFilter.tsx`.
6. **Pass or Escalate:** Tests pass $\rightarrow$ **Handoff**. If it fails 3 times (retry budget exhausted), the harness saves `checkpoint.md` and asks a human for help instead of looping forever.

### Guides (Before) vs. Sensors (After)
Based on Birgitta Böckeler's harness model, you need both **feedforward guides** and **feedback sensors**:

| Direction | Computational (Fast, Deterministic, CPU) | Inferential (Semantic Judgment, LLM) |
| :--- | :--- | :--- |
| **Guide (Before Acting)** | TypeScript LSP, code generators, codemods, bootstrap scripts. | `AGENTS.md`, `SKILL.md`, feature specs, architecture docs. |
| **Sensor (After Acting)** | Jest/Vitest tests, `tsc`, ESLint, Prettier, ArchUnit / dependency-cruiser. | Review sub-agent, `/code-review` skill, LLM judge. |

> **Outer Loop (Ralph Pattern):** For very long tasks, an outer loop can restart the agent with a completely fresh context window, telling it to read `plan.md` and `progress.md` on disk and continue from the next unchecked item.

---

## 4. `CLAUDE.md` vs. Skills vs. Subagents vs. Hooks

These four primitives are often confused, but each has a distinct job in the harness:

| Primitive | What It Is | When It Runs | Context Window | React Project Example |
| :--- | :--- | :--- | :--- | :--- |
| **`CLAUDE.md` / `AGENTS.md`** | Always-on house rules. | Automatically at session start. | Shared with main agent (always uses tokens). | *"Use `pnpm` + `Nx`. Keep components under `src/components/`."* |
| **Skills (`SKILL.md`)** | On-demand feature recipes. | Only when task matches description or `/skill` is invoked. | Loaded into main agent *only* when active. | *"How to scaffold a React component with MUI `sx` and RTL tests."* |
| **Subagents (`*.agent.md`)** | Isolated specialist helpers. | Delegated by parent agent with a focused brief & restricted tools. | **Separate, fresh context window** (returns only a short summary). | A read-only `test-analyzer` agent that reviews your Jest diff against team rules. |
| **Hooks** | Deterministic shell scripts. | Automatically on lifecycle events (`PreToolUse`, `PostToolUse`, `Stop`). | **Zero prompt tokens** (runs in shell; only errors enter context). | Auto-running `prettier --write` after every file edit, or blocking `rm -rf`. |

---

## 5. How Sub-Agents Divide a Single Big Task into Small Tasks

When a feature spans multiple layers (e.g., *"Add a `status` filter across the Orders API, React UI, and E2E tests"*), a single agent's context window gets polluted by reading dozens of files.

Instead, a **Parent Agent** acts as the tech lead and delegates to **Sub-Agents** with isolated contexts and non-overlapping file scopes:

```mermaid
flowchart TD
    classDef parent fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000
    classDef explore fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#000
    classDef gate fill:#ffebee,stroke:#b71c1c,stroke-width:2px,color:#000
    classDef worker fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px,color:#000
    classDef review fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,color:#000

    Parent["Parent Agent<br/>(Owns Goal, Plan & Final Integration)"]:::parent

    subgraph Phase1["Phase 1: Parallel Discovery (Read-Only)"]
        ExA["Explorer A<br/>Maps Orders API & Repo"]:::explore
        ExB["Explorer B<br/>Maps React Orders Page & MUI Theme"]:::explore
        ExC["Explorer C<br/>Maps Jest/RTL Test Fixtures"]:::explore
    end

    Gate["Contract Gate<br/>Parent (+ Human) Approves API & Component Props Contract"]:::gate

    subgraph Phase2["Phase 2: Parallel Implementation (Isolated Folders)"]
        W1["API Worker<br/>Owns src/orders/**"]:::worker
        W2["React UI Worker<br/>Owns apps/web/orders/**"]:::worker
        W3["Test Worker<br/>Owns tests/orders/**"]:::worker
    end

    Verify["Parent Integrates & Runs Affected Tests + Lint"]:::parent
    Review["Review Sub-Agent (Fresh Read-Only Context)<br/>Compares Git Diff vs. Plan"]:::review

    Parent --> ExA & ExB & ExC
    ExA & ExB & ExC --> Gate
    Gate --> W1 & W2 & W3
    W1 & W2 & W3 --> Verify
    Verify --> Review
```

### When to Delegate vs. Use One Agent
* **Delegate to Sub-Agents when:** Exploration can run in parallel across unrelated folders, workers own separate directories behind an agreed contract, or a reviewer needs a fresh, unbiased context.
* **Stay with One Agent when:** The change is small, tightly coupled, or the API/component contract is still being figured out.