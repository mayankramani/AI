# Context Engineering — Zero to Hero

> The art of deciding *what information enters an AI model's attention* — and what stays out. From basic token budgets to compaction, just-in-time retrieval, and multi-agent architectures.

| Core Concepts | Retrieval Strategies | Long-Horizon Techniques | Token Relationships |
| :---: | :---: | :---: | :---: |
| **7** | **3** | **3** | **n²** |

---

## 01 · What is Context?

**Context** is everything the model can "see" at the moment it generates a response — its working memory, bounded by a fixed-size window of tokens (typically 32K to 200K+ tokens, where 1 token ≈ 4 English characters). Once tokens leave the window, they are gone.

### What Fills the Context Window?

```mermaid
flowchart LR
    C1["you craft this"] --> SP["🗂 System Prompt<br/>instructions, persona, rules"]
    C2["you define these"] --> TD["🔧 Tool Definitions<br/>available functions & APIs"]
    C3["retrieved at runtime"] --> RD["📚 Retrieved Data / RAG Chunks<br/>external knowledge"]
    C4["grows over time"] --> MH["💬 Message History<br/>prior turns of the conversation"]
    C5["arrives each turn"] --> UM["👤 Current User Message"]

    subgraph CW["CONTEXT WINDOW (e.g. 128K tokens)"]
        SP
        TD
        RD
        MH
        UM
    end
```

> **Key Insight:** Context = all tokens the model reads before generating. **Context Engineering** is the practice of deciding what gets in and what stays out — at every step.

---

## 02 · Prompt vs. Context Engineering

| Prompt Engineering | Context Engineering |
| :--- | :--- |
| Focus: writing the *instructions* well | Focus: curating *all information* the model sees |
| Scope: mostly the system prompt text | Scope: system prompt + tools + history + retrieved data |
| Timing: happens before deployment, once | Timing: happens *every inference call*, dynamically |
| Goal: elicit specific behavior from one turn | Goal: maintain coherent behavior across many turns |
| Great for: classification, summarization, one-shot tasks | Great for: agents, long-running tasks, pipelines |
| Struggles with: multi-step agents over long sessions | Includes: deciding what to drop, compress, or retrieve |

### One-Shot vs. Iterative Loop

```mermaid
flowchart LR
    subgraph PE["PROMPT ENGINEERING (One-Shot)"]
        direction LR
        P1["Write prompt"] --> P2["LLM call"] --> P3["Answer ✓"]
    end

    subgraph CE["CONTEXT ENGINEERING (Iterative Loop)"]
        direction LR
        E1["Curate context"] --> E2["LLM call"] --> E3["Agent action<br/>→ new data"] --> E4["Curate again<br/>(drop / compress)"] --> E5["LLM call"]
        E5 -. "loop continues" .-> E3
    end
```

> Prompt engineering is writing a recipe card once. Context engineering is being the chef — choosing fresh ingredients for each dish, simplifying the menu, and ensuring nothing spoils before it's served.

---

## 03 · Context is a Finite Resource

LLMs use the Transformer architecture where every token attends to every other token (`n²` pairwise relationships). As context grows, attention gets stretched thin and recall degrades — a phenomenon called **context rot**.

### Context Rot — Recall Degrades as Window Fills

```mermaid
xychart-beta
    title "Context Rot: Model Accuracy vs. Tokens in Context Window"
    x-axis ["0", "8K (Good Zone)", "32K (Degrading)", "64K (Context Rot)", "128K+ (Severe Rot)"]
    y-axis "Model Accuracy (%)" 0 --> 100
    line [98, 95, 82, 58, 32]
```

### Three Causes of Context Rot

1. **Architectural limit (`n²`)**: 10K tokens = 100M pairwise relationships; attention spreads thinner with every token.
2. **Training distribution bias**: Models are trained mostly on shorter sequences and have less practice with very long-range dependencies.
3. **"Lost in the middle" effect**: LLMs recall information best from the *start* and *end* of context; content buried in the middle gets forgotten.

> **The Guiding Principle:** Find the smallest set of high-signal tokens that maximizes your desired outcome.

---

## 04 · Anatomy of Effective Context

### ① System Prompts — Find the Right Altitude

```mermaid
flowchart LR
    R["✗ Too Rigid<br/>Hardcoded if-else logic<br/>brittle, breaks on edge cases"] --- G["✓ Goldilocks Zone<br/>Specific enough to guide<br/>Flexible enough to adapt<br/>Organized with XML / Markdown"] --- V["✗ Too Vague<br/>High-level fluff<br/>model guesses intent"]
```

### ② Tools — Minimal and Unambiguous

| ✗ Bad Tool Design | ✓ Good Tool Design |
| :--- | :--- |
| Overlapping functions (`search` vs. `find`) | Each tool has one clear, distinct purpose |
| Vague parameter names (`input`, `data`, `value`) | Descriptive params (`customer_id`, `date_range_start`) |
| Returns huge raw payloads | Concise, token-efficient responses |
| Silent failures with no error guidance | Clear error messages guiding the next step |
| 20+ tools causing choice paralysis | Minimal viable set |

### ③ Examples — A Picture Worth 1000 Tokens

* **✗ Laundry List**: 40 redundant examples covering every edge case, wasting thousands of tokens.
* **✓ Canonical Set**: 5–10 diverse examples demonstrating distinct behaviors, including one explicit edge case showing `input → reasoning → output`.

### ④ Message History — Prune Aggressively

> **Practical Rule:** Once a tool result is processed, its raw output is noise. Clear processed tool outputs from deep history and retain only decisions and key findings.

---

## 05 · Context Retrieval Strategies

### Three Retrieval Patterns Compared

```mermaid
flowchart LR
    subgraph S1["1. Pre-Computed (RAG) — Fast (~150ms), Staleness Risk"]
        direction LR
        C1["📄 Corpus<br/>(pre-indexed)"] --> V1["🔍 Vector Search"] --> K1["Top-K Chunks"] --> L1["LLM Answers"]
    end

    subgraph S2["2. Just-in-Time (JIT) — Fresh & Lean, Slower"]
        direction LR
        A2["🤖 Agent<br/>(references)"] --> T2["🔧 Calls Tool<br/>(read_file, query)"] --> D2["📥 Loads Only<br/>What It Needs"] --> L2["Acts + Learns"]
    end

    subgraph S3["3. Hybrid — Balances Speed & Freshness (e.g. Claude Code)"]
        direction LR
        P3["CLAUDE.md<br/>(pre-loaded)"] --> DEC["Agent Decides:<br/>Pre-load or Explore?"]
        J3["glob / grep<br/>(JIT navigation)"] --> DEC
        DEC --> ACT3["Acts"]
    end
```

| Strategy | Speed | Context Size | Staleness Risk | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **Pre-computed (RAG)** | Fast | Controlled (Top-K) | Yes — index must stay fresh | Static knowledge bases, docs Q&A |
| **Just-in-Time (JIT)** | Slower | Minimal — on demand | No — reads live data | Code agents, file systems, live APIs |
| **Hybrid** | Mixed | Lean + adaptive | Partial — core pre-loaded | Most production agents |

---

## 06 · Long-Horizon Techniques

When tasks span hours and exceed the context window, three techniques prevent context rot:

1. **Compaction**: Summarize full history when nearing the limit, then start a fresh context window with the summary + recent files (~90% token reduction).
2. **Structured Note-taking**: Persist progress, decisions, and dependencies to external memory files (`NOTES.md`, to-do lists) read back at the start of each new window.
3. **Sub-agent Architectures**: Orchestrator holds a lean high-level plan while specialized sub-agents run deep work in isolated windows and return condensed 1–2K token summaries.

### Compaction — Distill and Continue

```mermaid
flowchart LR
    FULL["Context Window Full<br/>(dense history)"] --> SUM["🤖 Summarize<br/>keep decisions & bugs<br/>drop redundant outputs"]
    SUM --> BRIEF["📋 Summary<br/>+ 5 recent files<br/>(≈90% token reduction)"]
    BRIEF --> NEW["New Clean<br/>Context Window<br/>(agent continues)"]
```

### Sub-Agent Architecture — Isolated Contexts, Distilled Results

```mermaid
flowchart LR
    ORCH1["🤖 Orchestrator<br/>high-level plan · lean context"] --> SA["Sub-agent A<br/>deep research (50K+ internal)"]
    ORCH1 --> SB["Sub-agent B<br/>code analysis (30K+ internal)"]
    ORCH1 --> SC["Sub-agent C<br/>data processing (20K+ internal)"]

    SA --> SUM["📋 Condensed Summaries<br/>1–2K tokens each<br/>(no raw search data)"]
    SB --> SUM
    SC --> SUM

    SUM --> ORCH2["🎯 Orchestrator<br/>synthesizes & decides<br/>(still lean context)"]
```

| Technique | When to Use | Key Benefit | Watch Out For |
| :--- | :--- | :--- | :--- |
| **Compaction** | Long back-and-forth conversations | Maintains conversational flow | Overly aggressive — can lose subtle context |
| **Structured Note-taking** | Iterative work with clear milestones | Persistent memory with minimal overhead | Note format must be agent-readable |
| **Sub-agent Architecture** | Parallel research, complex analysis | Isolates context pollution between tasks | Coordination overhead from orchestration |

---

## 07 · Summary & Common Pitfalls

> **The Golden Rule:** Find the smallest set of high-signal tokens that maximizes the likelihood of your desired outcome.

### Common Pitfalls & Fixes

* **Oversized System Prompt**: Start minimal; add instructions only when you observe a specific failure mode.
* **Ambiguous or Overlapping Tools**: If a human can't pick the right tool in 2 seconds, redesign — one tool, one purpose.
* **Never Pruning Message History**: Clear processed tool results; retain only decisions and key findings.
* **Assuming Bigger = Better**: Context rot starts well before the limit; reranking to Top-3 beats dumping Top-20 raw chunks.
* **Ignoring Compaction**: Implement compaction early — start by clearing tool results, then add full summarization.
* **Skipping the Hybrid Strategy**: Pre-load stable reference context and use JIT tools for live, dynamic data.

### Learning Path — Beginner to Expert

1. **Beginner**: Understand what fills the context window and write minimal, clear system prompts.
2. **Intermediate**: Design single-purpose tools, prune message history, and account for `n²` context rot.
3. **Advanced**: Choose between Pre-computed RAG, JIT, and Hybrid retrieval using metadata signals.
4. **Expert**: Implement compaction, structured note-taking, and sub-agent orchestration; measure context efficiency alongside answer quality.

---

*Context Engineering — Zero to Hero · Based on Anthropic's Context Engineering article by Prithvi Rajasekaran, Ethan Dixon, Carly Ryan & Jeremy Hadfield.*
