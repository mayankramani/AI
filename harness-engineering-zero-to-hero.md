# Agent Harness & Loop Engineering — Zero to Hero

> **Agent = Model + Harness.** If you're not the model, you're the harness. A raw model is a text-prediction engine; it becomes an **agent** only when a harness wraps it in state, tool execution, feedback loops, and enforceable constraints.

| Harness Pillars | Core Primitives | Failure Modes | Loop Patterns |
| :---: | :---: | :---: | :---: |
| **4** | **6** | **3** | **2** |

---

## 01 · What Exactly Is a "Harness"?

A harness is **every piece of code, configuration, and execution logic that isn't the model itself**. The model contains the intelligence; the harness is the system that makes that intelligence *useful*.

### The Equation, Unpacked

```mermaid
flowchart LR
    MOD["🧠 Model<br/>tokens in → out"] --> PLUS["+"]
    subgraph HARN["⚙️ HARNESS"]
        direction TB
        H1["System prompts · Agentfiles"]
        H2["Tools · Skills · MCP"]
        H3["Filesystem · Sandbox · Browser"]
        H4["Orchestration · Sub-agents"]
        H5["Hooks · Middleware · Compaction · Recovery"]
    end
    PLUS --> HARN --> EQ["="] --> AG["🤖 Agent<br/>does real work"]
```

* **The engine vs. the car**: A Formula 1 engine on a workbench does nothing. Bolt it into a chassis with steering, brakes, telemetry, and a pit crew and it wins races. Two teams with the same engine finish minutes apart.
* **The philosophy**: Anytime your agent makes a mistake, engineer a durable fix into the harness (constraint, hook, or tool) so it can never make that exact mistake again.

---

## 02 · Why the Unbound Agent Fails

1. **Context rot (`the dumb zone`)**: Models get *worse* as context fills — stuffing every tool schema and log file grows the haystack.
2. **Long-horizon breakdown (`early stopping`)**: Multi-step work triggers poor decomposition, premature exits, and overly optimistic self-grading.
3. **Safety & trust (`non-determinism`)**: Instructions get ignored, dangerous commands run, and unvetted MCP server tool descriptions can prompt-inject the session.

| 📚 The Instinct: More Context | 🎯 The Discipline: Engineered Context |
| :--- | :--- |
| Dump the whole repo into the window | Reveal instructions **only when the task calls for them** |
| Add every MCP server "just in case" | Load tools just-in-time, not at startup |
| Write a 400-line style guide as an agentfile | Keep the agentfile a **checklist**, under ~60 lines |
| Result: attention diluted, cost up, quality down | Result: the model stays in its smart zone |

---

## 03 · Loop Engineering — The Cycle the Model Runs In

Agents run a **ReAct loop**: reason → act via a tool → observe → repeat. Loop engineering designs *what enters* that cycle, *what ends it*, and *what forces it to continue*.

### The Agent Loop — With Feedforward and Feedback

```mermaid
flowchart LR
    G["🎯 Goal + agentfile"] --> R["1. Reason / Plan"]
    R --> A["2. Act (tool)"]
    A --> O["3. Observe"]
    O --> V["4. Verify"]
    V --> R

    V --> HK["🪝 Stop Hook<br/>tests / typecheck / lint"]
    HK -- "PASS → silent" --> DONE["✅ Verified done → exit"]
    HK -- "FAIL → verbose" --> BLK["❌ Blocked from finishing<br/>errors re-enter loop"]
    BLK --> O
```

* **Feedforward**: Anticipate unwanted output *before* it happens (earned agentfile rules, allow-listed commands, restricted tools, JIT instructions).
* **Feedback (Back-pressure)**: Let the agent self-correct against real signals (tests, type checks, linters, logs, screenshots). Success stays silent; failure surfaces verbosely.

---

## 04 · The Four Highest-Leverage Configuration Points

### 1 · Agentfiles — The Baseline

* `AGENTS.md` / `CLAUDE.md` deterministically injected into the system prompt.
* Treat it like a **pilot's checklist** (under **60 lines**), not a 400-line style guide.
* **Earn every rule** from a real past failure or hard constraint; do not auto-generate (an ETH Zurich study of 138 agentfiles found LLM-generated ones *hurt* performance and raised cost by 20%+).

### 2 · Skills & Progressive Disclosure

Keep instructions and tools *hidden* until the task actually calls for them so the context window stays reserved for problem solving.

```mermaid
flowchart TD
    S1["Context on start:<br/>3 one-line skill names"] --> S2["🔒 deploy-runbook · 🔒 db-migrate · 🔒 pdf-parse"]
    S2 -- "task needs db-migrate" --> S3["🔓 db-migrate loaded<br/>full steps + tools, just-in-time"]
```

### 3 · Hooks & Back-Pressure

Deterministic scripts firing at lifecycle points (before tool call, after edit, on stop) that make verification non-optional.

```mermaid
flowchart TD
    D["Agent: 'I'm done'"] --> H["🪝 Stop Hook: tsc + tests"]
    H -- "FAIL → verbose" --> F["Errors re-enter loop"]
    H -- "PASS → silent" --> P["Exit allowed (0 tokens spent)"]
```

```bash
#!/usr/bin/env bash
# Fires when the agent tries to finish. Exit 0 = allowed to stop.
# Exit 2 = blocked; stderr is injected back into the agent's context.

out=$(npx tsc --noEmit 2>&1) && out+=$(npm test --silent 2>&1)

if [ $? -eq 0 ]; then
  exit 0                                  # ✅ silent — zero tokens spent
else
  echo "BLOCKED — fix these before finishing:" >&2
  echo "$out" >&2                         # ❌ verbose — exact errors re-enter the loop
  exit 2
fi
```

### 4 · Sub-Agents — The Context Firewall

Not roleplaying personas — strictly a mechanism for **context isolation**, **cost routing** (cheap models for discrete lookups), and **parallelism**.

```mermaid
flowchart TD
    P["Parent Agent<br/>(clean context)"] --> SUB["🔥 Sub-agent · isolated window<br/>40 noisy grep/bash calls trapped here"]
    SUB --> ANS["✅ One condensed answer returned"]
```

---

## 05 · Deriving the Primitives — Behavior → Harness Feature

| Behavior We Want | Harness Feature | Why the Model Can't Do It Alone |
| :--- | :--- | :--- |
| Durable state across sessions | **Filesystem + git** | Models only operate on the current context window; files outlive it and act as a shared ledger |
| Solve problems we didn't pre-tool for | **Bash + code execution** | General-purpose execution lets the agent invent its own tools on the fly |
| Act safely and at scale | **Sandbox** | Isolates execution, enforces allow-lists, and scales on demand |
| Observe and verify its own work | **Test runners · logs · browser** | Without a reality signal, agents skew positive when grading themselves |
| Know things past the knowledge cutoff | **Web search · memory files** | Weights are frozen; knowledge enters only via context injection |
| Survive a full context window | **Compaction · tool-output offload** | The model cannot summarize and discard its own history mid-run |

---

## 06 · Long-Horizon Loops — Ralph, Plans & Self-Verification

The **Ralph loop** intercepts exit, resets the context window to 0%, and preserves all state on the filesystem + git — making million-token tasks survivable.

```mermaid
flowchart LR
    I1["Iteration N<br/>context filling… 85%"] --> EX["Agent tries to exit<br/>'good enough?'"]
    EX --> INT["🪝 Intercept<br/>goal met?"]
    INT -- "No → reinject prompt" --> I2["Iteration N+1<br/>clean context · 0%"]
    I1 --> FS["🗂️ Filesystem + git<br/>plan.md · progress notes · code · tests"]
    FS --> I2
```

1. **Decompose into a plan file (`plan.md`)**: Explicit checkboxes give each fresh context window a resume point.
2. **Delegate wide work in parallel**: Independent subtasks fan out to isolated sub-agents; only summaries return.
3. **Verify every step against reality**: Hooks run test suites; concrete errors re-enter the loop.
4. **Capture the learning**: Failures become new agentfile rules or hooks — the **feedback flywheel**.

---

## 07 · The Context Budget — Smart Zone vs. Dumb Zone

```mermaid
xychart-beta
    title "Reasoning Quality vs. Context Window Utilization"
    x-axis ["0% (Smart Zone)", "35% (Lean Prompt + Skills)", "55% (Drift / Tool Dumps)", "80% (Dumb Zone)", "100% (Whole Repo)"]
    y-axis "Reasoning Quality" 0 --> 100
    line [95, 92, 65, 30, 15]
```

* **Avoid**: MCP server sprawl, auto-generated agentfiles, persona sub-agents.
* **Do**: Offload giant logs/outputs to disk (keep head/tail + pointer), disclose skills progressively, compact before crashing.

---

## 08 · Trade-Offs That Actually Bite

| Decision | Lean This Way For… | …At the Cost Of |
| :--- | :--- | :--- |
| More tools loaded up front | **Capability** on turn one | Instruction budget, context rot, injection surface |
| Progressive disclosure | **Clean context** & lower cost | An extra hop before the agent can act |
| Aggressive hooks | **Verified output**, less review toil | Slower loops; brittle if checks are flaky |
| Many sub-agents | **Isolation** & parallelism | Lossy summaries; parent loses raw detail |
| Long autonomous loops | **Unattended** progress | Bigger blast radius; needs sandboxing and git rollback |
| Harness tuned to one model | **Peak scores** on that model | Overfitting — swapping models or edit-tool formats degrades results |

---

## 09 · Why It Pays Off — and Where It's Going

* **Scales *with* model intelligence**: Smarter models unlock more from the same hooks and sub-agent architecture.
* **Token spend drops**: Progressive disclosure + cheap-model sub-agents routinely cut costs by **30–50%**.
* **Review toil shrinks**: Hooks catch obvious breakage so humans focus on architecture.
* **Transferable asset**: Encodes team standards and failure history in executable form.
* **Open problems**: Orchestrating hundreds of parallel agents on one codebase, self-analyzing harnesses, and just-in-time harness assembly.

> **Key Formula:** **Agentfile** constrains · **Skills** disclose · **Hooks** enforce · **Sub-agents** isolate · **Filesystem** remembers · **Sandbox** protects · **Compaction** survives · **Ralph loop** persists · **Flywheel** compounds.

---

*Agent Harness & Loop Engineering — Zero to Hero · Synthesized from published harness-engineering writing, LangChain's harness component breakdown, and Thoughtworks Technology Radar entries.*
