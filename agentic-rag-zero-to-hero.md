# Agentic RAG — A Visual Deep Dive

> From "retrieve → generate" pipelines to autonomous agents that plan, reflect, use tools, and collaborate. A visual tour of the architectures, workflow patterns, memory systems, and real-world use cases that define the next generation of Retrieval-Augmented Generation.

| Core Patterns | Workflow Styles | Memory Types | Taxonomy Types | Industry Use Cases |
| :---: | :---: | :---: | :---: | :---: |
| **4** | **5** | **4** | **7** | **7+** |

---

## 01 · What is Agentic RAG?

A vanilla RAG system is a single shot: `query → embed → retrieve → stuff into prompt → answer`. It breaks down the moment a task needs **multi-hop reasoning**, **real-time tool calls**, **iterative correction**, or **coordination between specialists**. Agentic RAG replaces that single-shot pipeline with one or more agents that own the workflow end-to-end.

* **Traditional RAG** — *One-shot retrieval + generation*: static pipeline, no self-correction, single index/single query, limited multi-step reasoning.
* **Agentic RAG** — *Agents orchestrate retrieval + reasoning*: plans and rewrites queries, reflects on its own output, uses tools/web search/APIs, multi-agent collaboration.
* **Agentic Document Workflows (ADW)** — *End-to-end document automation*: parses and structures docs, maintains state across steps, applies business rules, produces actionable output.

### Traditional RAG vs. Agentic RAG

```mermaid
flowchart LR
    subgraph TRAD["Traditional RAG (One-Shot)"]
        direction LR
        TQ["Query"] --> TR["Retriever<br/>(vector DB)"] --> TL["LLM<br/>(stuffed ctx)"] --> TA["Answer"]
    end

    subgraph AG["Agentic RAG (Control Loop)"]
        direction LR
        AQ["Query + context"] --> LOOP["Agent Loop<br/>Planner · Reflector<br/>Tool Use · Collaboration"]
        LOOP --> VDB["Vector DB"]
        LOOP --> WEB["Web Search"]
        LOOP --> API["APIs / DBs"]
        VDB --> ANS["Grounded Answer<br/>+ trace"]
        WEB --> ANS
        API --> ANS
        LOOP -. "re-plan / retry" .-> LOOP
    end
```

---

## 02 · The Four Agentic Patterns

Every flavor of Agentic RAG is built from four primitives: **Reflection**, **Planning**, **Tool Use**, and **Multi-Agent Collaboration**.

### Pattern 01 · Reflection — The Inner Critic

The agent grades its own output and refines until it clears an objective bar ("draft → review → revise" baked into the model loop).

```mermaid
flowchart LR
    Q["Question"] --> D["Generate Draft"]
    D --> C["Critic / Self-Review"]
    C --> CHK{"score >= tau?"}
    CHK -- "Yes" --> F["Final Answer"]
    CHK -- "No (loop <= N)" --> D
```

1. **Draft**: Generate the first attempt at an answer (or plan, or code).
2. **Self-evaluate**: A critic prompt (or separate model) scores the draft against an explicit rubric — groundedness, completeness, format.
3. **Decide**: If score ≥ threshold, return; otherwise capture the critique as targeted feedback.
4. **Refine**: Feed the feedback back into the generator with a hard cap (e.g., ≤ 3 iterations).

* **Use when**: Clear eval rubric, high-stakes/regulated output, mistakes are expensive.
* **Avoid when**: Tight latency budget (< 1 s), no good way to score quality, tasks are deterministic.
* **Real-world example**: **Self-RAG (arXiv:2310.11511)** trains an LLM to emit reflection tokens that gate retrieval and grade its own answer for groundedness.

```python
# Reflection loop — pseudo-code
def reflect_answer(question, max_iters=3, tau=0.85):
    draft = llm.generate(question)
    for i in range(max_iters):
        review = critic.score(draft, rubric)
        if review.score >= tau:
            return draft
        draft = llm.refine(draft, review.feedback)
    return draft  # best-effort after cap
```

### Pattern 02 · Planning — The Strategist

The agent thinks before it acts, breaking a fuzzy goal into a concrete, ordered plan — choosing *what*, *when*, and *in what order*.

```mermaid
flowchart LR
    G["Goal"] --> P["Planner<br/>decompose + order steps"]
    P --> S1["1. Pull 10-K filings"]
    P --> S2["2. Extract revenue trend"]
    P --> S3["3. Compare vs peers"]
    P --> S4["4. Compute risk score"]
    S1 --> R["Synthesized Report"]
    S2 --> R
    S3 --> R
    S4 --> R
```

1. **Understand goal**: Parse user intent, constraints, and success criteria.
2. **Decompose**: Emit an ordered list of sub-tasks (often as JSON) with dependencies.
3. **Execute**: Hand each sub-task to a retriever, tool, or another agent.
4. **Re-plan**: If a step fails or surfaces new info, adjust the remaining plan.
5. **Synthesize**: Aggregate step outputs into a single coherent answer.

* **Use when**: Multi-step/long-horizon goals, mixed tools/data sources, order & dependencies matter.
* **Avoid when**: Single-shot lookups, latency budget < 2 s, tasks change every turn (use ReAct).
* **Real-world example**: **LangGraph Plan-and-Execute Agent** generates a JSON plan up front, executes steps into shared state, and re-plans on failure.

```python
# Plan-and-execute — pseudo-code
def plan_and_run(goal):
    plan = planner.decompose(goal)           # [step1, step2, ...]
    state = {}
    for step in plan:
        result = executor.run(step, state)
        state[step.id] = result
        if result.needs_replan:
            plan = planner.revise(plan, state)
    return synthesizer.merge(state)
```

### Pattern 03 · Tool Use — Extending Reach

The agent escapes the limits of its training data by calling typed tools — search, vector DB, calculator, code interpreter, and business APIs.

```mermaid
flowchart LR
    AG(("Agent<br/>think · act · observe")) <--> T1["🔍 Search API"]
    AG <--> T2["📊 Vector DB"]
    AG <--> T3["🧮 Code / Calc"]
    AG <--> T4["🌐 External API"]
```

1. **Reason**: Write a *thought* identifying missing information.
2. **Pick**: Choose the right tool from a typed registry (name, schema, description).
3. **Call**: Emit a structured action with JSON arguments.
4. **Observe**: Append the tool's output to the conversation.
5. **Iterate or finish**: Loop until enough evidence exists to answer.

* **Use when**: Need fresh/private data, math/code/DB ops needed, connecting to enterprise systems.
* **Avoid when**: Tools are flaky/unauthenticated, sub-second latency mandatory, answer is already in the prompt.
* **Real-world example**: **Search-o1 (arXiv:2501.05366)** interleaves chain-of-thought with live web search calls.

```python
# ReAct-style tool loop — pseudo-code
def run_agent(question, tools, max_steps=8):
    history = [("user", question)]
    for _ in range(max_steps):
        step = llm.react(history, tools.schemas())
        if step.action == "final":
            return step.answer
        result = tools[step.action].call(step.args)
        history.append(("tool", result))
    raise RuntimeError("step budget exhausted")
```

### Pattern 04 · Multi-Agent Collaboration — The Team

Specialist agents divide the work; each has a narrow role and prompt, sharing results through a coordinator or a blackboard.

```mermaid
flowchart TD
    C["Coordinator<br/>delegates & merges"] --> A1["🔍 Retriever<br/>pulls docs"]
    C --> A2["🧠 Analyst<br/>reasons / scores"]
    C --> A3["✍️ Writer<br/>drafts answer"]
    A1 --> BB["🗂️ Shared Memory / Blackboard<br/>facts · citations · partial drafts"]
    A2 --> BB
    A3 --> BB
```

1. **Decompose by role**: Coordinator assigns retriever, reasoner, fact-checker, and writer roles.
2. **Parallel or sequential**: Independent steps run concurrently; dependent ones run in order.
3. **Share via blackboard**: Agents read/write shared state (memory, scratchpad, or message bus).
4. **Negotiate & vote**: Critic or majority vote resolves conflicts.
5. **Synthesize**: Coordinator merges contributions into an attributable answer.

* **Use when**: Task spans multiple domains, specialization + audit trail needed, steps can be parallelized.
* **Avoid when**: Coordination overhead > task cost, single agent + tools suffices, strict deterministic output needed.
* **Real-world example**: **LawGlance** (CrewAI + LangChain + Chroma) combines statute retrieval, web search for recent rulings, and legal-opinion synthesis.

```python
# Multi-agent crew — pseudo-code
shared = Blackboard()
retriever = Agent(role="retriever", tools=[chroma, web_search])
analyst   = Agent(role="analyst",   tools=[reasoner])
writer    = Agent(role="writer",    tools=[formatter])

# sequential pipeline (could also be parallel)
retriever.run(question, shared)
analyst.run(shared)
return writer.run(shared)
```

---

## 03 · Agentic Workflow Patterns

Five proven control-flow shapes for assembling LLM-powered systems (Anthropic Research & LangGraph).

### 1 · Prompt Chaining — Accuracy Through Sequential Steps

Decompose a task into ordered steps; each step refines the previous output. Trades latency for accuracy.

```mermaid
flowchart LR
    IN["Input"] --> L1["LLM Call 1<br/>Outline"] --> L2["LLM Call 2<br/>Verify gate"] --> L3["LLM Call 3<br/>Full draft"] --> OUT["Output"]
```

* **When to use**: Tasks with fixed, well-known sub-steps where each output cleanly feeds the next.
* **Example**: Generate marketing copy in English → verify brand voice → translate to French.
* **Real-world use case**: Document-creation pipeline (Anthropic cookbook) — outline → gate check → full expansion.
* **Tradeoffs**: Latency **High** · Cost **Med** · Accuracy **High**.

```python
# Prompt chaining — pseudo-code
outline = llm.call("Draft an outline for: " + topic)
if not validator.passes(outline):
    raise GateFailed(outline)
draft   = llm.call("Expand this outline: " + outline)
final   = llm.call("Polish for tone & brand voice: " + draft)
return final
```

### 2 · Routing — Send the Query to the Right Specialist

A classifier inspects the input and dispatches it to a specialized prompt, model, or sub-pipeline.

```mermaid
flowchart LR
    Q["Query"] --> R["Router<br/>classify intent"]
    R --> S1["Technical Support Agent"]
    R --> S2["Refunds Agent"]
    R --> S3["General-Inquiry Agent"]
    S1 --> OUT["Response"]
    S2 --> OUT
    S3 --> OUT
```

* **When to use**: Different input categories deserve distinct handling strategies or models of different cost/capability.
* **Real-world use case**: Tiered model serving (~70% simple FAQs to 7B local model, ~25% mid-tier, ~5% GPT-class) cutting inference costs 60–80%.
* **Tradeoffs**: Latency **Low** · Cost **Low** · Accuracy **Med-High**.

```python
# Routing — pseudo-code
def route(query):
    label = classifier.predict(query)   # cheap, fast
    if label == "tech_support":
        return support_agent.handle(query)
    elif label == "refund":
        return refund_agent.handle(query)
    elif label == "complex":
        return big_model.handle(query)
    return small_model.handle(query)
```

### 3 · Parallelization — Speed & Confidence via Concurrency

Run independent sub-tasks concurrently (sectioning), or generate multiple candidate answers and vote (voting).

```mermaid
flowchart LR
    T["Task"] --> W1["Worker A — moderate"]
    T --> W2["Worker B — generate"]
    T --> W3["Worker C — score"]
    W1 --> AGG["Aggregator<br/>merge / vote"]
    W2 --> AGG
    W3 --> AGG
    AGG --> RES["Result"]
```

* **When to use**: Sub-tasks are independent (reduce latency) or multiple opinions raise confidence (voting).
* **Real-world use case**: Content moderation with 2-of-3 voting (Anthropic).
* **Tradeoffs**: Latency **Low** · Cost **High** · Accuracy **High**.

```python
# Parallel voting — pseudo-code (asyncio)
async def judge(content):
    verdicts = await asyncio.gather(
        model_a.judge(content),
        model_b.judge(content),
        model_c.judge(content),
    )
    return majority(verdicts)   # 2-of-3 wins
```

### 4 · Orchestrator-Workers — Dynamic Task Delegation

A central orchestrator decides at runtime how to break the task down, delegates to specialist workers, then synthesizes.

```mermaid
flowchart LR
    T["Task"] --> O["Orchestrator<br/>plan · delegate · synthesize"]
    O --> W1["Worker — read code"]
    O --> W2["Worker — patch file"]
    O --> W3["Worker — run tests"]
    O --> W4["Worker — write PR"]
    W1 --> F["Final"]
    W2 --> F
    W3 --> F
    W4 --> F
```

* **When to use**: Sub-tasks are *not* known up front; the orchestrator decides on the fly based on input complexity.
* **Real-world use case**: Multi-source research agent dynamically spawning news, catalog DB, scraping, and earnings-summary workers.
* **Tradeoffs**: Latency **Med** · Cost **Med-High** · Accuracy **High**.

```python
# Orchestrator-workers — pseudo-code
def handle(task):
    plan = orchestrator.decide(task)        # runtime decomposition
    results = []
    for sub in plan.subtasks:
        worker = workers.pick(sub.kind)
        results.append(worker.run(sub))
    return orchestrator.synthesize(task, results)
```

### 5 · Evaluator-Optimizer — Iterative Refinement

One model generates; a second model evaluates and gives critique; the generator refines in a loop until quality criteria pass.

```mermaid
flowchart LR
    IN["Input"] --> GEN["Generator<br/>draft / refine"]
    GEN --> EV["Evaluator<br/>score + critique"]
    EV -- "passes threshold" --> OUT["Final Answer"]
    EV -. "critique / retry" .-> GEN
```

* **When to use**: Quality clearly improves with iteration AND you have an explicit evaluation rubric.
* **Real-world use case**: Iterative literary translation scoring fidelity, fluency, and register across 2–3 passes.
* **Tradeoffs**: Latency **High** · Cost **High** · Accuracy **V. High**.

```python
# Evaluator-optimizer — pseudo-code
def refine(prompt, max_iters=4, tau=0.9):
    draft = generator.make(prompt)
    for _ in range(max_iters):
        eval_ = evaluator.score(draft)
        if eval_.score >= tau:
            return draft
        draft = generator.make(prompt, feedback=eval_.critique)
    return draft
```

---

## 04 · The Memory Layer

An LLM is *stateless*; an **agent** behaves as if it remembers via a stack of in-context and external stores.

### Stateless LLM vs. Memory-Augmented Agent

| Stateless LLM (Goldfish) | Memory-Augmented Agent |
| :--- | :--- |
| Double-books the calendar — doesn't know what's scheduled | Reads & writes a calendar entity store before every booking |
| Resets tone & style every session — no user preferences | Personalizes from a per-user preference profile |
| Repeats failed search queries — no memory of dead ends | Logs failed queries to episodic memory — won't retry blindly |
| Forgets mid-task discoveries on the next call | Persists mid-task facts to a scratchpad / blackboard |

### The 4 Questions That Define the Memory Problem

1. **What happened before?** — Calendar booking, ticket history, prior decisions.
2. **What does this user want?** — Tone, format, preferences, language.
3. **What has the agent tried?** — Failed queries, dead-end branches, exceptions.
4. **What facts accumulated?** — Mid-task discoveries (file missing, API down).

### The Memory Stack (4 Tiers)

```mermaid
flowchart TD
    L1["In-Context (Working)<br/>~minutes · 128K–1M tokens · volatile · exact<br/>conversation · tool outputs · system prompt"]
    L2["Episodic<br/>hours–days · event log<br/>what happened — events, tool calls, outcomes"]
    L3["Semantic<br/>weeks–∞ · entity store<br/>what is true — facts, preferences, entities"]
    L4["Procedural<br/>months–∞ · skill / playbook · persistent · approximate<br/>how to do things — learned strategies, failure modes"]

    L1 --- L2 --- L3 --- L4
```

### The Memory Lifecycle — From Experience to Action

```mermaid
flowchart LR
    E["1. Experience<br/>user turn · tool result · event"] --> F["2. Filter<br/>salience? new?<br/>correction? error?"]
    F -. "noise → drop<br/>(raw transcript)" .-> DROP["🗑️ Dropped"]
    F --> S["3. Summarize<br/>extract fact +<br/>embed + metadata"]
    S --> VDB["4a. Vector DB<br/>semantic · HNSW/IVF"]
    S --> SDB["4b. Structured DB<br/>entities · versioned"]
    S --> LOG["4c. Append-Log<br/>episodic timeline"]
    VDB --> RET["5. Retrieve (Hybrid)<br/>vector + structured<br/>merge · re-rank"]
    SDB --> RET
    LOG --> RET
    RET --> ACT["6. Act<br/>grounded response"]
    ACT -. "action outcome becomes next experience" .-> E
```

### Memory Operations

#### 1. Write — Selective by Design

```mermaid
flowchart LR
    SS["📜 Session Stream<br/>(1000s of tokens)"] --> FILT["🎯 FILTER"]
    FILT --> O1["✅ preference: vegan"]
    FILT --> O2["✅ event: lunch booked"]
    FILT --> O3["✅ strategy: retry-on-503"]
    FILT -.-> X1["❌ raw traces / CoT"]
    FILT -.-> X2["❌ duplicate of prior"]
```

* Trigger on: explicit preferences, user corrections, task completions, error + recovery strategies.
* Drop: raw token-by-token traces, internal reasoning scratch, near-duplicates (> 0.92 similarity), unnecessary PII.

```python
# Selective end-of-session write — pseudo-code
def consolidate(session, store):
    summary = summarizer.extract(session, schema=[
        "preferences", "decisions", "outcomes", "errors"])
    for rec in summary.records:
        near = store.search(rec.text, k=3)
        if near and near[0].score > 0.92:
            store.merge(near[0].id, rec)   # dedupe
        else:
            store.insert(rec, ts=now(), agent=session.agent_id)
```

#### 2. Retrieve — Hybrid by Default

```mermaid
flowchart TD
    Q["Query: 'billing issues last 30 days for user 42'"] --> VS["🧠 Vector Search<br/>embed(query), top-K cosine"]
    Q --> SQ["🗄️ Structured Query<br/>user_id=42 AND ts > now() - 30d"]
    VS --> MRG["🔀 Merge + Re-rank<br/>RRF / weighted score"]
    SQ --> MRG
```

```python
# Hybrid retrieve — pseudo-code
def hybrid_retrieve(query, user_id, k=10):
    sem  = vector_db.search(
             embed(query), k=k,
             filter={"user_id": user_id, "age_days": "<30"})
    stru = sql.query(
             "SELECT * FROM tickets WHERE user_id=? "
             "AND ts > now()-interval '30 day'", user_id)
    return rrf_merge(sem, stru, k=k)
```

#### 3. Decay & Versioning — Fighting Stale Facts

```mermaid
flowchart LR
    V1["user.role v1<br/>'Engineer' (2024-Q1)<br/>superseded"] --> V2["user.role v2<br/>'Tech Lead' (2026-Q2)<br/>current ✓"]
    V2 -.-> V3["v3 (future)"]
```

* **Temporal decay**: Weight relevance by `exp(-λ · age)`.
* **Versioned entity records**: Never overwrite; insert a new version and mark the prior version as superseded.

```python
# Decay-weighted retrieval + versioned upsert
def score(mem, query_emb, lam=0.01):
    sim = cosine(mem.emb, query_emb)
    age = (now() - mem.ts).days
    return sim * exp(-lam * age)    # temporal decay

def upsert_entity(store, entity_id, attr, value):
    prev = store.current(entity_id, attr)
    if prev:
        store.mark_superseded(prev.version_id, ts=now())
    store.insert_version(entity_id, attr, value, ts=now())
```

#### 4. Multi-Agent Memory — The Consistency Triangle

```mermaid
flowchart TD
    subgraph A["A. Central + Locks<br/>(strong consistency · throughput ↓)"]
        A1["A1"] --> CS["🔒 Central Store"]
        A2["A2"] --> CS
        A3["A3"] --> CS
    end

    subgraph B["B. Namespaces<br/>(no conflicts · duplication risk)"]
        B1["B1"] --> NS1["ns:B1"]
        B2["B2"] --> NS2["ns:B2"]
        B3["B3"] --> NS3["ns:B3"]
    end

    subgraph C["C. Append-Only Log<br/>(eventual consistency · read cost ↑)"]
        C1["C1"] --> LOG["… eₙ, eₙ₊₁, eₙ₊₂ …"]
        C2["C2"] --> LOG
        C3["C3"] --> LOG
    end
```

```python
# Optimistic concurrency on shared entity store
def safe_update(store, entity_id, mutate_fn):
    for _ in range(5):                    # retry budget
        record, version = store.read(entity_id)
        new = mutate_fn(record)
        if store.cas(entity_id, version, new):  # compare-and-swap
            return new
    raise ConflictError(entity_id)
```

#### 5. Evaluate — Catching Silent Failures

| Metric | Question Answered | Formula | Target SLO |
| :--- | :--- | :--- | :---: |
| **Recall** | Did we surface the relevant memory at all? | `\|retrieved ∩ relevant\| / \|relevant\|` | `≥ 0.85` |
| **Precision** | How much noise rode along? | `\|retrieved ∩ relevant\| / \|retrieved\|` | `≥ 0.70` |
| **Faithfulness** | Did the answer actually use retrieved memory? | `judge(answer, retrieved)` | `≥ 0.90` |
| **Staleness** | How often is the surfaced fact outdated? | `\|stale\| / \|retrieved\|` | `< 0.05` |

```python
# Nightly memory regression eval — pseudo-code
def eval_memory(golden, retriever):
    metrics = {"recall": [], "precision": [], "stale": []}
    for q, relevant in golden:
        got = retriever.search(q, k=10)
        ids = {m.id for m in got}
        metrics["recall"].append(len(ids & relevant) / len(relevant))
        metrics["precision"].append(len(ids & relevant) / len(ids))
        metrics["stale"].append(staleness_judge(got))
    return {k: mean(v) for k, v in metrics.items()}
```

---

## 05 · Taxonomy of Agentic RAG Systems

| # | Archetype | Core Workflow | Pros | Cons | Best For | Real-World Example |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **Single-Agent RAG** | Query → classify → pick tool (vector DB or web) → retrieve → answer | Easy to build/debug, low overhead, cheap | Weak multi-step reasoning, tool ceiling | FAQ bots, single-corpus Q&A | IBM Granite-3-8B + LangChain + ChromaDB |
| **02** | **Multi-Agent RAG** | Coordinator splits → retriever, analyst, writer collaborate → merge | Modular, focused prompts, mix tools | High coordination cost, redundant calls | Multi-domain synthesis, NL2SQL + RAG | AgentFlow (Planner · Executor · Verifier · Generator with Flow-GRPO) |
| **03** | **Hierarchical Agentic RAG** | Manager plans → delegates to specialists → integrates & ships | Scales to large workflows, clean separation | Manager bottleneck, orchestration complexity | Enterprise research, long-running automation | crewAI manager + WeaviateTool + ExaSearchTool + Groq |
| **04** | **Corrective Agentic RAG (CRAG)** | Retrieve → grade → if weak: rewrite query / web search → re-retrieve | Reduces hallucinations, self-recovers | Extra LLM calls (cost/latency), needs loop guard | Medical, legal, compliance, open-domain | LangGraph CRAG (arXiv:2401.15884) + Chroma + Tavily |
| **05** | **Adaptive Agentic RAG** | Classify query complexity → no-retrieval / single-step / multi-step | Cost-aware, low latency on simple Qs | Classifier accuracy critical, harder eval | High-traffic support, mixed workloads | Adaptive-RAG (arXiv:2403.14403) |
| **06** | **Graph-Based Agentic RAG** | Extract entities → expand sub-graph → fuse with text → reason & verify | Multi-hop reasoning, structured + text | Needs curated KG & graph DB infra | Healthcare, drug discovery, compliance | GeAR (arXiv:2412.18431) |
| **07** | **Agentic Document Workflows (ADW)** | Parse doc → maintain state → retrieve refs → apply business rules → emit output | Replaces manual ops, persistent workflow state | Heavier infra, requires rule encoding | Contracts, invoices, insurance claims | LlamaCloud Invoice Payments / Contract Review / Claims |

---

## 06 · Traditional vs. Agentic vs. ADW

| Feature | Traditional RAG | Agentic RAG | Agentic Document Workflows |
| :--- | :--- | :--- | :--- |
| **Focus** | Isolated retrieval + generation | Multi-agent reasoning & tool use | Document-centric end-to-end ops |
| **Context maintenance** | Limited | Memory modules | State across multi-step workflow |
| **Dynamic adaptability** | Minimal | High | Tailored to document workflows |
| **Workflow orchestration** | None | Multi-agent orchestration | Multi-step document processing |
| **External tools / APIs** | Basic (vector DB) | Extensive (search, DBs, code) | Deep business-rule integration |
| **Scalability** | Small datasets | Multi-agent systems | Enterprise-scale documents |
| **Complex reasoning** | Simple Q&A | Multi-step | Structured across documents |
| **Primary apps** | QA, knowledge search | Multi-domain reasoning | Contracts, invoices, claims |
| **Strengths** | Simple, quick to build | Accurate, collaborative | End-to-end automation |
| **Challenges** | Weak context | Coordination complexity | Infra + domain standardization |

---

## 07 · Where Agentic RAG Shines — by Industry

* **Healthcare** (`graph-rag`, `corrective`, `multi-agent`): Clinical decision support fusing patient records, literature, and trial data across disease ↔ symptom ↔ treatment graphs.
* **Education** (`adaptive`, `multi-agent`): Personalized tutors retrieving curriculum content, assessing learner progress, and generating adaptive practice.
* **Legal & Contracts** (`adw`, `hierarchical`): Summarize contracts, surface risky clauses, cross-check precedents, flag compliance gaps (LawGlance, LlamaCloud Contract Review).
* **Finance & Risk** (`graph-rag`, `orch-workers`): Financial summaries, real-time multi-signal fraud detection, scenario-based risk modeling.
* **Customer Support** (`multi-agent`, `routing`): Twitch's agentic workflow with RAG on Amazon Bedrock orchestrating CRM, content, and pricing tools for ad-sales proposals.
* **Document-Centric Ops** (`adw`, `evaluator-optimizer`): Invoice payments, insurance claims, and research-paper report generation with state and business rules.
* **Scientific Research** (`graph-rag`, `reflection`): Combine structured experimental data with unstructured literature via citation-graph traversal.

---

## 08 · Worked Example: An ADW for Invoice Payments

**Scenario:** An accounts-payable team receives a PDF invoice from a tier-1 supplier. An Agentic Document Workflow (LlamaCloud pattern) executes 7 steps autonomously and ships a cited payment recommendation in under a minute.

```mermaid
flowchart LR
    INV["PDF Invoice<br/>(from supplier)"] --> ORCH["ADW Orchestrator<br/>state · plan · delegate<br/>Parser · Retriever · Verifier · Planner"]

    ORCH <--> MEM["Workflow State / Memory<br/>invoice ctx · partial results · audit trail"]

    ORCH --> T1["Contracts Vector DB"]
    ORCH --> T2["ERP / Budget API"]
    ORCH --> T3["Tax Rules API"]
    ORCH --> T4["Fraud-Signal API"]
    ORCH --> T5["Cash-flow Forecast"]

    T1 --> REP["Payment Report<br/>structured + cited"]
    T2 --> REP
    T3 --> REP
    T4 --> REP
    T5 --> REP

    REP --> APP["Approver<br/>human-in-the-loop"]
```

1. **Parse & structure the invoice** (`LlamaParse / Azure Document Intelligence`): Extract vendor, invoice number, line items, totals, payment terms (Net 30, 2/10 discount), and PO reference.
2. **Retrieve the matching contract** (`Redis Vector Store + LlamaIndex`): Query the contract index for vendor + PO to pull the MSA, pricing schedule, and SLA.
3. **Verify terms (CRAG-style)** (`corrective RAG + reflection`): Compare line items to contract pricing; if a unit price exceeds the contracted tier, grade evidence as insufficient and re-query amendments & addenda.
4. **Multi-hop business-rule reasoning** (`ERP API · Tax API · Fraud API`): Check budget allocation, approver delegation matrix, duplicate/anomaly fraud signals, and tax jurisdiction rules.
5. **Identify optimization opportunity** (`planning + tool use`): Spot the 2% early-payment discount (2/10 Net 30) and compute ROI vs. cash-flow forecast.
6. **Generate actionable output** (`JSON + human-readable PDF`): Emit a structured payment-recommendation report with amount, payment date, approver, savings, risk flags, and inline contract citations.
7. **Human-in-the-loop sign-off** (`human-AI collaboration`): Route to the right AP approver while keeping the agent warm to answer follow-up questions about its reasoning trace.

---

> *"The defining unit of agentic RAG is not the model itself but the **control loop** wrapped around it. What used to be a **prompt-engineering** exercise turns into a **workflow-engineering** one."*  
> — Synthesis informed by the Singh et al. survey (`arXiv:2501.09136`, 2025)

### References

* Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG (Singh et al., 2025) — `arXiv:2501.09136`
* LangGraph Corrective RAG (CRAG) & Adaptive RAG Tutorials
* Adaptive-RAG: Learning to Adapt by Question Complexity — `arXiv:2403.14403`
* Corrective Retrieval Augmented Generation (CRAG) — `arXiv:2401.15884`
* GeAR: Graph-Enhanced Agent for RAG — `arXiv:2412.18431`
* Case study: Twitch + Amazon Bedrock — agentic workflow for ad sales
