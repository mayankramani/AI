# Loop Engineering — Zero to Hero

Loop engineering is the discipline of designing AI agent systems that move from a trigger to a verified outcome through repeated execution, observation, verification and improvement.

Prompt engineering optimizes one instruction. Context engineering chooses what the model can see. Loop engineering chooses the system around the model: trigger, execution, verification, stopping conditions, human checkpoints and improvement.

## 1. Prompt, Context and Loop Engineering

| Layer | Unit of work | What is optimized | Human role |
|---|---|---|---|
| Prompt engineering | One exchange | Instruction and response shape | Writes the prompt |
| Context engineering | One agent run | Files, tools, memory and visible history | Curates what enters context |
| Loop engineering | A repeatable outcome | Trigger, acceptance, verification, escalation and learning | Sets judgment and risk checkpoints |

## 2. The Core ReAct Loop

The simplest useful agent loop is:

```text
Goal -> Reason -> Act -> Observe -> Update context -> Repeat
```

For coding agents, the loop usually looks like:

1. Understand the goal.
2. Inspect the codebase.
3. Make a bounded change.
4. Run tests or other verification.
5. Read the real error or result.
6. Revise and retry.
7. Stop only when acceptance evidence passes or escalation occurs.

A single loop is useful, but it needs explicit goals and termination. An agent that cannot answer “what done means?” can run forever or stop arbitrarily.

## 3. The Four Loop Levels

### Loop 1 — Agent Loop

The agent loop is the execution primitive: a model reasons, calls tools, receives results and repeats until it thinks it can stop.

Use it when:

- The path to completion is variable.
- Multiple tools or conditional branches are needed.
- The task is an atomic, bounded action or a small workflow.

Common failure: tools run, but there is no independent evidence that the output is correct.

### Loop 2 — Verification Loop

The verification loop wraps execution with deterministic or semantic grading.

| Grader type | Example | Strength | Cost |
|---|---|---|---|
| Deterministic | tests, type-check, schema, lint, link checker | Fast, repeatable | Lower |
| Semantic | LLM judge, rubric, policy review | Catches framing or intent problems | Higher |
| Human | subject-matter expert or approver | Handles judgment and ambiguous requirements | Highest |

Deterministic verification should usually run first. Escalate to semantic or human review only when the lower-cost checks pass or cannot decide the risk.

### Loop 3 — Event-Driven Loop

The event-driven loop is triggered by infrastructure:

- Pull request opened
- Ticket created
- Alert fired
- CVE published
- Webhook received
- Schedule reached

Event-driven loops need idempotency. The same event may be delivered twice. They also need state compaction, deduplication and bounded retry windows so continuous streams do not grow the context or cost forever.

### Loop 4 — Hill-Climbing Loop

Every run produces traces:

- Input and trigger
- Tools called
- Outcomes and failures
- Verification feedback
- Human corrections
- Tokens, latency and cost
- Final outcome

An analysis process can turn repeated traces into improvements:

- Improve prompts
- Add or remove tools
- Improve graders
- Tighten acceptance criteria
- Add escalation rules
- Update memory or skills
- Add a hook or automated guard

Harness changes must be evaluated and reviewed. A trace is evidence, not permission to change production behavior automatically.

## 4. Anatomy of a Well-Designed Loop

### 1. A clear goal

Write acceptance criteria before execution.

Good:

- All unit tests pass.
- The diff changes only the requested module.
- No secret or credential appears in logs.
- The PR has one focused rollback path.

Weak:

- Improve the code.
- Make the system more reliable.
- Generate the best answer.

### 2. A bounded tool set

Give the loop only the tools needed for the task. Useful coding tools include:

- Read/write files
- Run tests
- Query logs
- Search documentation
- Open or update a work item
- Commit or create a pull request
- Escalate to a human

Extra tools increase cost and security blast radius.

### 3. Context management

Maintain a structured attempt log:

```text
Attempt 1: hypothesis A -> failed: missing import
Attempt 2: hypothesis B -> failed: same root class, different call
Attempt 3: hypothesis C -> passed unit tests, two integration failures remain
```

Summarize older iterations before starting new ones. Store full evidence externally and keep only relevant findings in context.

### 4. Termination logic

Define four different exits:

| Exit | When |
|---|---|
| Success | Acceptance evidence passes |
| Retry | Evidence identifies a recoverable strategy change |
| Failure | A bounded iteration or tool budget is exhausted |
| Escalation | Human judgment, credentials or a policy decision is required |

### 5. Error handling

Do not retry the same action after the same error indefinitely.

For recoverable errors:

- Capture the exact error.
- Summarize the relevant code or state.
- Change hypothesis.
- Retry only if the next action can differ.

For hard blockers:

- Stop.
- Preserve the evidence.
- Escalate with a concise package.
- Avoid continuing with a guessed credential or requirement.

## 5. Common Loop Patterns

### Retry Loop

Use for short, atomic tasks with clear pass/fail criteria.

Good for:

- A function against unit tests
- A schema-valid JSON result
- A link or build check
- A small API query

Risks:

- Infinite retries
- Repeating the same approach
- Spending tokens after the task becomes impossible

Required guards:

- Maximum attempts
- Maximum tool calls
- Same-error threshold
- Strategy-change rule

### Plan-Execute-Verify Loop

Use for multi-step work where early mistakes compound.

The agent first produces a plan, executes a bounded step, verifies it and resumes or replans.

Good for:

- Refactoring
- New service setup
- Multi-file implementation
- Data migrations

Required guards:

- A plan checkpoint
- Per-step acceptance
- Replanning on evidence of a wrong assumption
- Independent verification for high-impact steps

### Explore-Narrow Loop

Use when the correct solution is not known.

The agent investigates several hypotheses, uses intermediate evidence to rank them and prunes weak paths.

Good for:

- Unknown debugging failures
- Unfamiliar APIs
- Performance investigation
- Architecture alternatives

Required guards:

- Maximum hypothesis count
- Early pruning
- Separate context for evidence-heavy exploration
- A final comparison of trade-offs

### Human-in-the-Loop

Use when requirements or consequences cannot be encoded reliably.

Good for:

- Ambiguous product decisions
- Production database changes
- Auth or payment behavior
- Regulatory approval
- Irreversible operations

Interrupt only at meaningful checkpoints. Do not ask the human to approve every low-risk action.

## 6. Team-Level Agentic SDLC Loop

Individual loops can improve output within one run. A team-level loop moves work across the software lifecycle:

```text
Trigger -> Execution -> Verification -> Outcome -> Improvement
                        |             |
                        +-- mini-loop -+
```

### 1. Trigger

Examples:

- Pull request opened
- Ticket assigned
- CVE published
- Incident alert fired
- Release candidate created

### 2. Execution

Specialist agents or workers investigate, reproduce, draft changes, run tests and collect evidence.

### 3. Verification

Checks may include:

- Unit, integration and end-to-end tests
- Static analysis
- Security and policy review
- Schema or migration validation
- Human intent review
- Risk- and blast-radius-based approval

### 4. Outcome

A loop succeeds only when an outcome is accepted. Output alone is not success.

Examples:

- A merge-ready PR
- A triaged and mitigated incident
- A patched service
- A reviewed and approved design
- A closed vulnerability

### 5. Improvement

The trace returns to the loop design:

- Update acceptance criteria
- Improve tool descriptions
- Add a missing test
- Tighten escalation thresholds
- Change human gate conditions
- Add an agentfile or hook rule
- Remove unnecessary context or tools

## 7. Human Autonomy Matrix

| Risk | Agent autonomy | Human checkpoint | Example |
|---|---|---|---|
| Low | High | Review sampling or exception | formatting, docs links, low-risk unit repair |
| Medium | Conditional | Human approval for final intent | feature implementation, generated tests |
| High | Low | Approval before execution or ship | auth, database migration, production deploy |
| Critical | None for final action | Explicit authorization and audit | financial transaction, destructive operation |

The correct checkpoint depends on reversibility, blast radius, data sensitivity and policy—not simply whether the model appears confident.

## 8. Staff-Level Pattern Selection

| Situation | Recommended system | Rejected alternative | Reason |
|---|---|---|---|
| A fixed command must pass | Single retry loop | Large multi-agent loop | Verification is cheap and coordination adds no value |
| A feature spans several modules | Plan-execute-verify | One-shot generation | Ordered evidence limits compounded mistakes |
| Root cause is unknown | Explore-narrow loop | Immediate implementation | Intermediate results can falsify hypotheses |
| Requirements are ambiguous | Human-in-the-loop | Fully autonomous loop | Human judgment is required before the acceptance target is stable |
| Work arrives continuously | Event-driven loop | Manual prompting | Infrastructure becomes the trigger |
| Quality must improve over time | Verification + hill-climbing | Static prompt review | Traces create repeatable learning |
| Change is regulated or destructive | Human approval plus deterministic controls | Agent decides and acts | Compliance and reversibility require explicit evidence and authorization |

Staff-level architecture should document:

- What starts the loop
- What evidence proves success
- What evidence permits retry
- How many retries are allowed
- What triggers escalation
- Who owns the outcome
- What state survives between iterations
- How the loop improves safely

## 9. Staff-Level Trade-Offs

| Decision | Gain | Sacrifice | Choose it when |
|---|---|---|---|
| Fast retry loop | Low latency and cost | Less robust verification | Task is bounded and reversible |
| Aggressive verification | Fewer escaped errors | More latency and compute | Quality is more valuable than first-pass speed |
| Event-driven automation | Continuous response | State, deduplication and operational complexity | Work already arrives as stable events |
| Human at every step | Strong judgment | Slow throughput | Risk or ambiguity is high |
| Human only on exceptions | High throughput | Some escaped or low-confidence decisions | Deterministic and semantic graders are reliable |
| Many specialist agents | Separation of objectives | Coordination and context loss | Subtasks have independent acceptance criteria |
| A single general agent | Simpler operation | Context and responsibility become tangled | Task scope is small |
| Automatic harness updates | Fast improvement | Dangerous behavioral drift | Restricted to experiments with evals and rollback |
| Human-approved harness updates | Safer improvement | Slower learning | Production systems need governance |

## 10. Context and Tool Budgets

Loop engineering is not only about retry logic. Context and tool capacity are loop resources.

Rules:

- Keep logs structured and compact.
- Offload full tool output to external storage.
- Preserve the exact failure signal.
- Do not repeat a tool call that has the same result and no changed context.
- Stop broad exploration when the top hypothesis is disproved.
- Summarize after a bounded number of iterations.
- Prune stale branches.

A tool-call budget can be applied per iteration, per retry or per task. The budget should trigger a strategy change rather than an identical retry.

## 11. Failure Modes

| Failure | Signal | Correction |
|---|---|---|
| No exit condition | Agent restarts or declares success repeatedly | Add acceptance evidence and maximum iterations |
| No strategy change | The same failed approach repeats | Add same-error threshold and alternate hypothesis |
| Context overflow | Tool history replaces the task | Summarize, offload and prune |
| Flaky verification | The same valid output alternates pass/fail | Stabilize tests and isolate external dependencies |
| Self-grading optimism | The agent reports success without evidence | Add independent deterministic grader |
| Over-aggressive autonomy | Agents act on uncertain requirements | Add human gate and approval scope |
| Expensive trace collection | Every run records unlimited data | Sample correctly while retaining failures and outcomes |
| Success metric is wrong | Agents optimize output instead of value | Measure shipped, merged and mitigated outcomes |

## 12. Production Metrics

Measure verified outcomes instead of activity alone:

- Accepted outcomes per run
- Accepted outcomes per dollar
- Time from trigger to verified outcome
- Retry count per outcome
- Human minutes per outcome
- Percentage of runs requiring escalation
- False-pass rate
- False-block rate
- Repeated-failure removal rate
- Rollback or correction rate

Do not optimize token volume or agent turns. They are cost and activity measures, not customer or engineering outcomes.

## 13. Minimum Production Blueprint

A practical initial loop should include:

1. One explicit trigger.
2. A short acceptance rubric.
3. A bounded tool allow-list.
4. Structured attempt and failure logs.
5. Deterministic verification.
6. Maximum iterations and tool calls.
7. A human escalation package.
8. State persistence outside the model context.
9. Idempotency for event triggers.
10. Traces and outcome metrics.
11. A review process for harness changes.
12. A rollback mechanism.

Start with a narrow loop, prove that it finishes real work, and only then add event automation, hill climbing or more agents.
