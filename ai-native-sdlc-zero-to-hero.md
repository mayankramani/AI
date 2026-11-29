# AI-Native SDLC — Zero to Hero

> Agents write the code in hours. The *process around the code* still runs at human speed — and that is where your gains disappear. This guide walks the six stages, the committed-artifact chain that links them, and the governance ladder that makes it safe in a regulated enterprise.

| SDLC Stages | Committed Artifacts | Governance Rungs | The Loop |
| :---: | :---: | :---: | :---: |
| **6** | **6** | **3** | **∞** |

---

## 01 · Code Is No Longer the Bottleneck

The traditional SDLC runs six discrete phases — **plan, design, build, test, deploy, maintain** — each owned by a different role, with work moving between them via documents, tickets, and sign-offs. When implementation collapses from weeks to hours, the ceremony around it stops paying for itself.

### What Happens When Only the Build Phase Speeds Up

```mermaid
flowchart LR
    subgraph TRAD["TRADITIONAL — Balanced Phases"]
        direction LR
        TP["Plan"] --> TD["Design"] --> TB["Build<br/>(old constraint)"] --> TT["Test / Review"] --> TDep["Deploy"] --> TM["Maintain"]
    end

    subgraph AG["AGENTS ADDED TO BUILD ONLY — Same Total Elapsed Time"]
        direction LR
        AP["Plan<br/>(still human speed)"] --> AD["Design<br/>(still human speed)"] --> AB["⚡ Build<br/>(hours)"] --> Q["🚧 Review Queue<br/>(agents out-produce humans)"] --> AT["Test / Review<br/>(still human speed)"] --> ADep["Deploy<br/>(still human speed)"]
    end
```

### Three Things Become True at Once

1. **The bottleneck relocates (`plan · review · deploy`)**: Build collapses to hours while plan, review/test, and deploy keep their original length.
2. **Controls stop matching reality (`line-by-line review`)**: Reading every line cannot keep pace once an agent writes most of the diff — you either build a queue or ship under-reviewed.
3. **Governance cost rises (`weekly / monthly committees`)**: Every extra change multiplies the number of exceptions waiting on the same calendar slot.

> **Security team worked example:** Security teams are sized for *human* output. When agents multiply code volume, either the review queue grows unbounded or code ships under-reviewed. Security and policy checks themselves have to run at agent speed.

---

## 02 · The Committed-Artifact Chain

In the traditional SDLC a handoff is a ticket assignment, meeting, or sign-off email. In the AI-native SDLC a handoff is a **merge**. Every stage reads the artifact the previous stage wrote and commits its own artifact for the next stage.

### End-to-End Committed-Artifact Loop

```mermaid
flowchart LR
    S1["01 Plan<br/>intent.md"] --> S2["02 Design<br/>spec.md"]
    S2 --> S3["03 Build<br/>plan.md → diff"]
    S3 --> S4["04 Test<br/>evals + green CI"]
    S4 --> S5["05 Deploy<br/>PR + gate"]
    S5 --> S6["06 Maintain<br/>monitors"]
    S6 -. "breach → new intent.md" .-> S1
```

> **Human judgement sits above the loop — at each gate, not inside each step.** And the git history *is* the audit trail: author, timestamp, and full revision history come for free.

### Artifact Reference Table

| Stage | Artifact | Written By | Approved / Verified By | Triggers | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **01 · Plan** | `intent.md` | Originator + agent | Product owner | Requirements & design pass | Proto-spec in originator's words: problem, outcome, affected systems, constraints, open questions. |
| **02 · Design** | `spec.md` | Agent | Product owner (+ tech lead if higher risk) | Plan mode | Combined requirements + design spec constrained by brand, security, compliance, and UX skills; flags contradicting policies. |
| **03 · Build** | `plan.md` | Agent in plan mode | Engineer (+ tech lead if higher risk) | Implementation | Files that change, order of work, risks, and proof tests — standalone enough for another engineer to execute. |
| **03–04 · Build/Test** | `diff + tests` | Agent | Toolchain (`make test`, build log, screenshot diff) | Pull request | Self-verified implementation; failing test committed first for bug fixes, protected by a hook. |
| **05 · Deploy** | `PR + findings` | Agent passes + human code owner | Human via branch protection | The pipeline | Severity-ranked review passes (bugs, security, compliance) + agent fixes + human approval in PR history. |
| **06 · Maintain** | `incident record` | Monitoring agent (stateless, headless) | Service owner / on-call | A new `intent.md` | Deterministic detector triggers 2σ diagnosis or 3σ PR/runbook; writes diagnosis back in `intent.md` format. |

### Legacy Systems — Pick One Source of Truth per Artifact

| Configuration | Authoritative Record | How the Other Side Stays in Sync | Best When |
| :--- | :--- | :--- | :--- |
| **Repo-first** | Markdown artifacts in git | Legacy system references the commit | Engineering-led orgs — one tool, one timestamp authority *(cleanest)* |
| **Legacy-first** | Jira / ServiceNow / requirements tool | Agent reads at session start and writes back via MCP connector | Regulated orgs where auditors depend on the tool *(safe)* |
| **Linkage only** | Both (accepted duplication) | Artifact notes record ID; record notes commit SHA | Starting point for a transition *(interim)* |

---

## 03 · The Six Stages, Rebuilt

### 01 · Plan — Capture as `intent.md`

* Originator brainstorms with the agent in their own words → committed as `intent.md` in an `intent/` folder in the product repo.
* Product owner reviews and merges — the merge *is* the decision record. **Prerequisites:** none.

```markdown
# Intent: claims status self-service
Author: J. Ortiz (claims operations)
Status: draft

## Problem
Customers phone the contact center to ask where their claim is.
Handlers spend ~1/3 of call time on status-only queries.

## Proposed outcome
Customers see claim status, next step and expected date in the portal.

## Affected users and systems
Claims handlers, portal team, claims-core API.

## Constraints
No new PII in the portal session. Existing authentication only.

## Open questions
Do third-party loss adjusters need access?
```

### 02 · Design — Requirements and Design Collapse

* Agent reads accepted `intent.md`, applies brand, security, compliance, and UX skills, and writes `spec.md` while explicitly flagging contradicting policies.
* Product owner reviews and resolves flagged concerns with policy owners. **Prerequisites:** `intent.md` + policies written as skills.

```text
Read the attached intent.md and produce a requirements and design spec
for integrating it into our existing codebase.

Apply the skills available to you so the plan conforms to our brand
guidelines, security policies and UX standards.

Document the spec fully as spec.md, ready to hand to the engineering team.

// the important half:
Describe clearly any areas of concern, especially where you cannot
satisfy contradicting policies.
```

### 03 · Build — Nothing Is Implemented Without an Accepted Plan

* **Plan mode**: Agent reads the codebase without editing and produces `plan.md`; implementation only starts after acceptance.
* **Drift control**: If implementation departs from the plan, update `plan.md` in the same commit (enforced via hook).
* **Three build-phase knowledge layers**:
  * **`CLAUDE.md`**: Under a page; build/test/lint commands, conventions, architecture map, and corrections when the agent repeats a mistake twice.
  * **Skills (`SKILL.md`)**: Institutional knowledge applied consistently, signed off by the policy owner, updated centrally.
  * **Hooks**: Deterministic guardrails — fast and scoped to the changed file during Build; heavy checks belong at commit/PR; human-asking hooks belong at Deploy.
* **Parallel sessions vs. subagents**: Parallel sessions (separate git worktrees) raise throughput; subagents run inside one session as scoped helpers (verifier, simplifier, researcher).

```markdown
# Plan: claims status self-service

## Files that change
portal/src/claims/StatusPanel.tsx (new)
claims-api/routes/status.py
claims-api/tests/test_status.py

## Order of work
1. Add status endpoint behind existing auth
2. Panel against the endpoint
3. Wire into the portal nav

## Risks
claims-core API rate-limits at 50 rps; the panel must cache.

## Proof
test_status.py covers the four claim states; screenshot matches the mock.
```

### 04 · Test — Every Session Checks Its Own Work

* Give the agent a quantifiable feedback loop (build, test, lint, or screenshot diff).
* Bug fixes start with a committed failing test; a hook blocks editing test files during a fix task.
* **Continuous evals**: 20–50 real tasks run non-interactively in CI on a schedule and on any change to `CLAUDE.md`, skills, or hooks; every production incident becomes a permanent eval.

```markdown
## Verifying your work

- Build: make build (must finish with "Build succeeded")
- Test:  make test  (all green; never skip or delete a failing test)
- Lint:  make lint  (zero warnings)

Run all three before reporting any task complete, and paste the output.
If a test fails, fix the code, not the test.
```

### 05 · Deploy — Review in Both Directions

* **Agent gives & receives reviews**: Runs consistent passes (bugs, security, compliance against `spec.md` and `plan.md`) per `REVIEW.md` and pushes fixes when tagged on comments.
* **Separation of duties**: The agent that wrote the code cannot approve it; branch protection requires a human code owner.
* **Hooks as approval gates**:

```bash
#!/bin/bash
# Production deploys require a named release authorization
cmd=$(jq -r '.tool_input.command' < /dev/stdin)

if [[ "$cmd" == *"deploy"* && "$cmd" == *"production"* ]]; then
   if [ -z "$RELEASE_APPROVAL" ]; then
     echo "Production deploys need a release authorization." >&2
     exit 2   # exit 2 blocks the action; the message goes to the agent
   fi
fi
exit 0
```

#### Tiering Autonomy by Environment

| Environment | Agent May… | Human Involvement | Enforced By |
| :--- | :--- | :--- | :--- |
| **Development** | Deploy freely | None *(low risk)* | Permission tier |
| **Staging** | Deploy, run rollback rehearsals | Notified, not blocking *(medium)* | Permission tier + CI checks |
| **Production** | Prepare the release only | Named release manager authorises *(gated)* | Hook + branch protection |

### 06 · Maintain — The Loop Closes

* **Deterministic detection**: A version-controlled, unit-tested script watches a metric against a rolling baseline (no model in detection).
* **Tiered response (`bands.yaml`)**: `1σ` log only; `2σ` read-only diagnosis; `3σ` open a PR or trigger a pre-approved rollback runbook; diagnosis written back as a new `intent.md`.

```yaml
metric: ci_test_failure_rate
baseline: rolling_30d
rules: western_electric

tiers:
  1sigma:
    action: log
  2sigma:
    action: diagnose
    tools: "Read,Grep,Bash(gh run view *)"
  3sigma:
    action: propose
    routes: [pull_request, runbook:rollback-deploy]
```

* **Worked triggers**: CI failure rate > 3σ (quarantine flaky test / revert PR), post-deploy 5xx > 3σ (pre-approved rollback), PR cycle time drift (leadership report), scheduled weekly security scan (bounded PR or wider `intent.md`).

---

## 04 · The Governance Ladder

Governance moves from *after-the-fact review* to *enforcement at the moment of action*.

1. **Advisory — `CLAUDE.md`**: Shared working knowledge at repo root; makes the agent *informed*.
2. **Consistent — Skills**: Version-controlled institutional policy signed off by policy owners; makes violations *rare*.
3. **Deterministic — Hooks (`allow · ask · block`)**: Runs on every matching action; makes violations *close to impossible*.

> **Core rule:** A skill makes violations rare; a hook makes them close to impossible. Pair them for any policy that must always hold.

### Settings Precedence (Managed Settings Win)

```mermaid
flowchart TD
    M["🔒 MANAGED SETTINGS (Strongest)<br/>platform / IT admin via MDM<br/>engineers cannot edit, override, or side-load past these"]
    R["📦 REPO SETTINGS<br/>.claude/settings.json, skills, hooks, REVIEW.md<br/>shared by team, reviewed in PRs, version controlled"]
    L["👤 LOCAL / SESSION (Weakest)<br/>engineer's own preferences and prompts<br/>most flexible, least authoritative"]

    M --> R --> L
```

### Regulated Baseline Controls

| Setting | Control It Provides | Gap It Closes |
| :--- | :--- | :--- |
| `permissions.deny` | Keeps secrets out of context; blocks network egress through tools | Accidental credential exposure in transcripts |
| `permissions.allow` | Pre-approves the safe inner loop (git, build, test, lint) | Prompt fatigue training people to blindly click approve |
| `disableBypassPermissionsMode` | No engineer, project file, or CLI flag can widen rules | Local override of central policy |
| `sandbox` + `failIfUnavailable` | OS-level filesystem and network isolation; refuses to start if unavailable | Shell commands reaching the network past tool-level denies |
| `sandbox.credentials` | Denies reads of `~/.ssh`, `~/.aws/credentials`; strips named secrets | Sandboxed shell bypassing file-tool deny rules |
| `allowManagedHooksOnly` | Approval gates are the *only* hooks that run | Local hook replacing or shadowing a compliance gate |
| `strictKnownMarketplaces` | Every skill, agent, hook, and tool arrives via approved marketplace | Unvetted capability side-loaded from home directory |
| `requiredMinimumVersion` | Refuses to start below the approved floor | Controls enforced by an unassessed build |

---

## 05 · Adoption Order ≠ Stage Order

```mermaid
flowchart LR
    W0["Wave 0 (No Prereqs)<br/>CLAUDE.md · Skills · intent.md<br/>Feedback Loop · Hooks"] --> W1["Wave 1 (Basics)<br/>Design Pass (spec.md)<br/>Plan Mode · Parallel Sessions"]
    W1 --> W2["Wave 2 (Review Gate)<br/>Continuous Evals<br/>PR Review Loop · CI/CD"]
    W2 --> W3["Wave 3 (Closed Loop)<br/>Autonomous Maintenance<br/>Recurring Codebase Scans"]
```

* **Wave 0 (No prerequisites)**: `CLAUDE.md`, first policy as a skill, version-controlled `intent.md` home, single-command verification loop, first approval gate as a hook.
* **Wave 1 (Needs basics)**: Stage 02 requirements & design pass (`spec.md`), Stage 03 plan mode, parallel sessions in git worktrees.
* **Wave 2 (Needs review gate)**: Continuous evals in headless CI, PR review loop with branch protection, CI/CD integration.
* **Wave 3 (Closing the loop)**: Autonomous maintenance + recurring codebase scans (requires rehearsed rollback and deterministic detection scripts).

---

## 06 · How You Know It Worked (Metrics)

| Stage | Leading Indicator | Lagging Indicator | Source |
| :--- | :--- | :--- | :--- |
| **01 Plan** | Time from first conversation to committed `intent.md` (weeks → hours) | Survival rate: share of intents accepted into Design vs. closed | git history on intent home |
| **02 Design** | Elapsed time between `intent.md` and `spec.md` commits | Requirements rework: `spec.md` commits after first `plan.md` | git timestamps / `git log` |
| **03 Build** | Share of changes merging from first implementation pass | Rework cycles per change; diff still matching `plan.md` | PR metadata |
| **03 CLAUDE.md** | How often agent repeats a mistake the file should have caught | Time to first merged PR for a new team member | git / PR history |
| **03 Skills** | Time from policy approval to updated skill merging | Review findings citing that policy trending toward zero | PR on skill folder |
| **04 Test** | First-pass CI success rate for agent-written changes | Review time per PR; change failure rate | CI system / incident tracker |
| **04 Evals** | Eval pass rate over time; time for incident → permanent eval | Regressions caught in CI vs. found in production | eval suite / incident tracker |
| **05 Review** | Time to first review (minutes); comments resolved autonomously | Defects & vulnerabilities caught pre-merge vs. production | PR history / incident tracker |
| **05 Hooks** | Time spent waiting at each approval gate | Gate violations reaching production, before vs. after | OpenTelemetry / incident tracker |
| **05 CI/CD** | Share of pipeline failures triaged without paging a human | DORA metrics | pipeline logs / deployment tooling |
| **06 Maintain** | Time from band breach to `intent.md` in triage queue | Share of findings becoming merged fixes; repeat incidents | detection log / PR history |

> **Read together:** Throughput without rework rate is a vanity metric.

---

## 07 · Summary, Pitfalls & Self-Assessment

### Traditional vs. AI-Native SDLC

| Stage | Traditional SDLC | AI-Native SDLC |
| :--- | :--- | :--- |
| **Plan** | Committee workshops, sign-offs, manual write-ups | Pain points synthesised straight from source into `intent.md` |
| **Design** | Separate analyst spec parsed again by designers | Compressed into one session guided by versioned skills in git |
| **Build** | Handwritten code/tests; docs after the fact | Generated code/tests; institutional knowledge in `CLAUDE.md` & skills |
| **Test** | QA gates at stage boundaries | Continuous evals + every session verifies its own work |
| **Deploy** | Humans review every line; inconsistent governance | Agentic review + hooks as gates; human review on critical/regulated code |
| **Maintain** | Humans watch production for bugs | Deterministic monitors + agents write breaches back as `intent.md` |

### Common Pitfalls

* **Speeding up Build only**: Gains are absorbed by upstream/downstream queues and reviewer burnout.
* **Using a skill where a hook is required**: Skills are advisory; hard rules need deterministic hooks.
* **Two sources of truth, forever**: Declare one authoritative system per artifact so auditors don't get conflicting answers.
* **Adding sessions past review capacity**: Throughput is bounded by how many streams one engineer can review properly.
* **Letting the agent edit its own tests**: Block test-file edits during fix tasks with a hook.
* **Closing the loop before rollback is proven**: Rehearse single-command rollback in staging first.
* **A bloated `CLAUDE.md`**: Read in full every session — keep it under a page.
* **Approval prompts inside the build loop**: Keep asking hooks at the Deploy gate, not mid-build.

### Self-Assessment Checklist (12 Points)

- [ ] `CLAUDE.md` exists at repo root, is under a page, and is updated when the agent repeats a mistake.
- [ ] At least one policy is a version-controlled, owner-signed skill.
- [ ] Non-engineers can commit `intent.md`.
- [ ] One command verifies build, test, and lint and exits non-zero on failure.
- [ ] Plans (`plan.md`) are committed before code and checked against the merged diff.
- [ ] Every PR gets an automated review pass against `REVIEW.md`.
- [ ] At least one approval gate is a deterministic hook.
- [ ] Managed settings are centrally owned (no local side-loading).
- [ ] An eval suite gates configuration changes.
- [ ] Rollback is a single rehearsed command exercised in staging.
- [ ] A deterministic detector can invoke the agent headlessly.
- [ ] One source of truth is declared per artifact.

**Scoring:** `0–2` Traditional SDLC · `3–5` Assisted (Build only) · `6–8` Artifact-driven · `9–10` Governed & agentic · `11–12` AI-native (loop closed).

---

*AI-Native SDLC — Zero to Hero · Based on Anthropic's AI-native SDLC playbook from the Applied AI team.*
