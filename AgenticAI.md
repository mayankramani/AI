# Agentic AI — Beyond Generative AI

> A developer-focused visual guide to Agentic AI: what it is, how it differs from Generative AI, the anatomy of an AI agent, the Perceive → Reason → Act → Learn loop, and how to build agent loops, ReAct, and RAG agents in Python — with worked enterprise examples.

| Code Examples | Step Loop | Core Components | Enterprise Demos | 
| ----- | ----- | ----- | ----- | 
| **5** | **4** | **3** | **2** | 

## 01 · What is Agentic AI?

Imagine an AI that doesn't just answer questions, but actually helps you **solve complex problems**. Welcome to Agentic AI — where artificial intelligence becomes your personal problem-solver.

> **Old AI:** follow strict rules, wait for instructions.
>
> **Agentic AI:** think, plan, act — independently.

Agentic AI represents a significant evolution from traditional generative AI. While generative AI focuses on **creating content** or responding to prompts, agentic AI can pursue goals on its own. In short, it can:

* **Plan & execute autonomously (`goal-driven`)**: Takes a high-level goal and autonomously plans and executes the complex, multi-step tasks needed to reach it — without a human scripting every move.

* **Decide & act (`minimal human intervention`)**: Makes decisions and takes real actions — calling APIs, updating systems, sending messages — with minimal human supervision.

* **Break down goals (`decomposition`)**: Splits a big, fuzzy objective into smaller, manageable, executable sub-steps and tackles them in sequence.

* **Learn & adapt (`feedback loop`)**: Learns and adapts from previous interactions and outcomes, course-correcting to do better next time.

> **In one line:** An AI agent reasons about how to achieve a goal, using the inputs and tools at its disposal.

## 02 · Generative AI vs Agentic AI

Both are built on large language models — but they behave very differently. Generative AI is **reactive**; Agentic AI is **proactive**.

### Side-by-Side Characteristics

* **Generative AI**

  * Responds to specific prompts

  * Creates content based on the input you give it

  * Provides static, one-time responses

  * Limited to generating text, images, or code

  * Requires detailed human guidance for each task

* **Agentic AI**

  * Sets and pursues complex goals independently

  * Creates multi-step action plans

  * Adapts and learns from previous attempts

  * Makes decisions and course corrections

  * Works across multiple systems and tools

  * Demonstrates reasoning and strategic thinking

### Comparison Table

| Dimension | Generative AI | Agentic AI | 
| ----- | ----- | ----- | 
| **Trigger** | A single prompt | A goal | 
| **Output** | One static response | A sequence of actions + a result | 
| **Autonomy** | **Low** — needs guidance per task | **High** — self-directs | 
| **Tools** | None (text in → text out) | Calls APIs, databases, services | 
| **Memory** | Usually stateless | Maintains state & memory across steps | 
| **Learning** | Fixed at inference | Adapts from feedback & outcomes | 

## 03 · Agentic AI vs AI Agents

These two terms sound almost identical and are constantly mixed up — but to an engineer they describe two **different scopes of autonomy**. An **AI Agent** is a single worker that does one task you assign it. **Agentic AI** is a system that owns a goal, decides what tasks are even needed, and orchestrates one or more agents to get there.

> **AI Agent:** "Do this task for me." (a tool that executes)
>
> **Agentic AI:** "Achieve this goal for me." (a system that decides)

### Definition Breakdown

* **AI Agent — the task doer**

  * Built to perform a **specific, predefined task**

  * Reacts to your command — does exactly what it's told

  * Little to no independent decision-making

  * Usually a single tool / single skill (chatbot, autocomplete)

  * No long-term goal, no self-orchestration

  * Stops when the one task is done

* **Agentic AI — the goal owner**

  * Pursues a **high-level goal** autonomously

  * Plans, decides *which* tasks are needed and in what order

  * Coordinates multiple tools / sub-agents to get there

  * Maintains state & memory across many steps

  * Learns from outcomes and course-corrects

  * Keeps going until the *goal* is met

### How They Relate — Agentic AI Orchestrates AI Agents

```
flowchart LR
    G["🎯 Goal<br/>'resolve refund'"] --> B["🧠 Agentic AI<br/>plan · decide · route<br/>memory + reasoning<br/>course-correct"]

    B --> A1["🔧 Agent: Lookup Order<br/>queries the DB"]
    B --> A2["🔧 Agent: Check Policy<br/>reads refund rules"]
    B --> A3["🔧 Agent: Issue Refund<br/>calls payment API"]

    A1 -. "results back" .-> B
    A2 -. "results back" .-> B
    A3 -. "results back" .-> B

```

> **Read the diagram:** The agents are the hands; Agentic AI is the brain that decides which hand to use, when. Every Agentic AI *contains* agents — but a lone agent is not Agentic AI.

### Comparison Table

| Dimension | AI Agent | Agentic AI | 
| ----- | ----- | ----- | 
| **Scope** | One specific task | An end-to-end goal | 
| **Autonomy** | **Low** — does what it's told | **High** — self-directs | 
| **Decision-making** | Minimal / rule-based | Plans, reasons, prioritizes | 
| **Orchestration** | Runs alone | Coordinates many agents/tools | 
| **Memory & state** | Usually stateless | Persistent across steps | 
| **Learning** | Static behavior | Adapts from feedback | 
| **Stops when…** | The task is done | The goal is achieved | 
| **Analogy** | A calculator | An accountant using calculators | 

### A 1:1 Engineering Example — "Handle a customer refund"

* **If you build an *AI Agent***

  * **You** decide the steps; the agent does just one

  * e.g. a `lookupOrder(orderId)` chatbot skill

  * Returns the order status — and stops

  * A human (or your code) must call the next step

  * No awareness of "refund" as a goal

* **If you build *Agentic AI***

  * **It** decides the steps from the goal "refund this customer"

  * Looks up the order → checks the policy → validates eligibility

  * Decides: refund, partial refund, or escalate

  * Calls the payment API, emails the customer, logs the case

  * If a step fails, it retries or replans — then confirms the goal is met

#### Same Request, Two Execution Paths

```
flowchart LR
    REQ["📩 'Refund order #8842'"]

    subgraph AI_AGENT["AI AGENT — 1 task"]
        direction LR
        LO["🔧 lookupOrder()<br/>returns status → stops"] -.-> HUM["🧍 human does<br/>the rest…"]
    end

    subgraph AGENTIC_AI["AGENTIC AI — owns the goal"]
        direction LR
        PL["🧠 Plan<br/>decompose goal"] --> LP["lookup +<br/>check policy"] --> RN["refund +<br/>notify"] --> GM["✅ Goal met"]
    end

    REQ --> LO
    REQ --> PL

```

> **Engineer's takeaway:** Build an AI Agent when the steps are known. Build Agentic AI when the steps must be figured out. In practice, modern systems combine both: Agentic AI is the conductor, AI Agents are the orchestra.

## 04 · Anatomy of an AI Agent

An AI agent is an autonomous application that uses the **reasoning capabilities of an LLM** to pursue a goal. Under the hood, every agent has three primary components.

### The Three Core Components

```
flowchart LR
    IN["Goal + Inputs"] --> M["🧠 Model<br/>reason · plan · respond"]
    M <--> O["🔄 Orchestration<br/>memory · state · plan"]
    M --> T["🛠 Tools<br/>APIs · data · actions"]
    O --> T
    T --> API["External APIs<br/>CRM · email · DB · cloud"]
    T --> DB["Data Stores<br/>docs · vectors · records"]

```

1. **Model (`the reasoning brain`)**: The LLM used to **reason over the goal**, determine the plan, and generate a response. It's the decision-maker that figures out *what* to do and *in what order*.

2. **Tools (`hands in the world`)**: Tools **fetch data, perform actions, or run transactions** by calling other APIs or services — a web search, a PDF reader, a code runner, a CRM lookup, an email sender.

3. **Orchestration (`memory & control loop`)**: Maintains **memory and state** — the approach, the plan being followed, which tools were used, and the data provided or fetched — so the agent can act coherently across many steps.

## 05 · How Agentic AI Works

Every agent runs a continuous four-step problem-solving loop: **Perceive → Reason → Act → Learn**. The loop repeats, and each pass makes the agent smarter.

### The Perceive → Reason → Act → Learn Loop

```
flowchart LR
    P(("👁 Perception<br/>gather data")) --> R(("🧠 Reasoning<br/>understand it"))
    R --> A(("⚡ Action<br/>decide & do"))
    A --> L(("📈 Learning<br/>improve"))
    L --> P

```

1. **Perception — gather data**: The agent collects data from the world around it: the user's request, documents, database records, API responses, sensor input — whatever signals are relevant to the goal.

2. **Reasoning — understand what's going on**: It processes that data with the LLM to understand the situation, identify what matters, and decide what the next best step is. This is where decomposition and planning happen.

3. **Action — decide what to do, then do it**: Based on its understanding, the agent takes action — calling a tool, querying a system, sending a message, or triggering a workflow. This is the step generative AI can't do alone.

4. **Learning — improve over time**: It learns from feedback and experience, adapting its approach so future runs are faster, cheaper, and more accurate. The loop then repeats.

## 06 · Build a Minimal Agent in Python

Every line of the `step()` method maps 1:1 to the four-step loop:

| Step | Method | Role | 
| ----- | ----- | ----- | 
| **Perceive** | `memory.recall()` | Pull the context relevant to the goal from short- and long-term memory. | 
| **Reason** | `llm.decide()` | The LLM chooses the next tool + arguments, or decides it is done. | 
| **Act** | `tool.run()` | Execute the chosen tool and capture its result. | 
| **Learn** | `memory.store()` | Persist the decision + outcome so the next loop is smarter. | 

### `agent.py` — Core Perceive → Reason → Act → Learn Loop

```
from dataclasses import dataclass

@dataclass
class Tool:
    name: str
    description: str
    run: callable                       # fn(args: dict) -> str

class Agent:
    def __init__(self, llm, tools, memory):
        self.llm    = llm                        # any chat / LLM client
        self.tools  = {t.name: t for t in tools}
        self.memory = memory                     # short + long term state

    def step(self, goal):
        # 1. PERCEIVE  – pull relevant context
        context  = self.memory.recall(goal)

        # 2. REASON    – LLM picks the next action
        decision = self.llm.decide(goal, context, self.tools)

        # 3. ACT       – run a tool, or finish
        if decision.is_final:
            return decision.answer
        result = self.tools[decision.tool].run(decision.args)

        # 4. LEARN     – persist the outcome
        self.memory.store(goal, decision, result)
        return None                               # keep looping

    def run(self, goal, max_steps=8):
        for _ in range(max_steps):
            answer = self.step(goal)
            if answer is not None:
                return answer
        raise RuntimeError("agent did not converge")

```

### `wire_tools.py` — Giving the Agent Tools and a Goal

A tool is just a function plus a description. The LLM reads those descriptions to decide which one to call — this is the heart of **tool / function calling**.

```
# --- define a couple of tools the agent is allowed to call ---
def web_search(args):
    return search_api.query(args["q"])[:3]

def send_email(args):
    mailer.send(to=args["to"], subject=args["subject"], body=args["body"])
    return "email sent"

tools = [
    Tool("web_search", "Search the web for fresh facts", web_search),
    Tool("send_email", "Send an email to a recipient",  send_email),
]

agent = Agent(llm=ChatModel("gpt-4o"), tools=tools, memory=VectorMemory())
agent.run("Find this week's AI news and email a summary to dev@acme.io")

```

> **What just happened:** One goal → many autonomous steps. The agent calls `web_search` (act), reads the results (perceive), reasons about whether it has enough, drafts a summary, then calls `send_email` — without you scripting that order.

## 07 · Real-World Example: Customer Support

### Generative AI vs Agentic AI Approach

* **Generative AI approach**

  * Provides a generic troubleshooting response

  * Gives basic, one-size-fits-all support info

  * Requires a human to step in for anything complex

  * Stops at words — takes no action

* **Agentic AI approach**

  * Analyzes the specific problem in context

  * Checks product docs and the customer's history

  * Diagnoses root cause and acts to resolve it

  * Updates the customer and learns from the outcome

### The Agentic AI Flow, Step by Step

```
flowchart TD
    S1["1. Analyze the specific problem"] --> S2["2. Check product documentation"]
    S2 --> S3["3. Retrieve customer purchase history"]
    S3 --> S4["4. Diagnose potential root causes"]
    S4 --> S5["5. Suggest a personalized solution"]
    S5 --> S6["6. Initiate replacement or repair"]
    S6 --> S7["7. Update communication channels"]
    S7 --> S8["8. Learn from the interaction"]
    S8 -. "improve future runs" .-> S1

```

1. **Analyze the specific problem**: Parses the customer's message to understand the exact issue, not a generic category.

2. **Check product documentation**: Retrieves the relevant manuals and known-issue articles for that exact product and model.

3. **Retrieve customer purchase history**: Pulls the order record, warranty status, and prior tickets from the CRM.

4. **Diagnose potential root causes**: Cross-references symptoms with documentation to pinpoint the likely cause.

5. **Suggest a personalized solution**: Recommends a fix tailored to this customer's product, history, and entitlement.

6. **Initiate replacement or repair**: Takes the real action — creates the replacement order or books the repair.

7. **Update communication channels**: Emails / messages the customer with confirmation, tracking, and next steps.

8. **Learn from the interaction**: Feeds the outcome back into its memory to improve future responses.

## 08 · Enterprise Example: Supply Chain Optimization

Agentic AI shines on messy, multi-system, continuously-changing problems. Inventory and logistics is a perfect fit.

### Inventory & Logistics Agent Flow

```
flowchart LR
    P["📉 Predict<br/>shortages"] --> N["🤝 Negotiate<br/>with suppliers"]
    N --> O["🚚 Optimize<br/>shipping routes"]
    O --> A["📦 Adjust<br/>procurement"]
    A --> S["💰 Save<br/>cost ↓"]

```

* **Predict shortages (`forecasting`)**: Anticipates inventory shortfalls before they happen using demand signals and trends.

* **Negotiate with suppliers (`autonomous action`)**: Automatically reaches out and negotiates terms with suppliers to restock in time.

* **Optimize shipping (`routing`)**: Plans the most efficient shipping routes to balance speed and cost.

* **Adjust procurement (`strategy`)**: Continuously tunes procurement strategy as conditions change.

> **Outcome:** Minimize costs and maximize efficiency — automatically, around the clock. The agent perceives the state of the supply chain, reasons about risk, acts across procurement and logistics systems, and learns from every cycle.

## 09 · Agentic Workflow Patterns in Code

The minimal loop is the foundation. Production agents layer on three battle-tested patterns: **ReAct**, **multi-agent orchestration**, and **stateful graphs**.

### ① ReAct — Reason + Act in a Prompt Loop

The model interleaves `Thought → Action → Observation` until it can answer. No framework needed — just a prompt contract and a small parser.

```
flowchart LR
    Q["Question + Scratchpad"] --> LLM["LLM<br/>Thought + Action"]
    LLM --> CHK{"Contains 'Final:'?"}
    CHK -- "Yes" --> ANS["Return Final Answer"]
    CHK -- "No" --> ACT["Run Tool<br/>tools[tool](args)"]
    ACT --> OBS["Append Observation<br/>to Scratchpad"]
    OBS --> LLM

```

```
import json

REACT_PROMPT = """You can use tools. Always answer in this format:
Thought: <your reasoning>
Action: <tool_name>[<json args>]
(repeat Thought / Action after each Observation)
Final: <the answer>"""

def react(llm, tools, question, max_turns=6):
    scratchpad = ""
    for _ in range(max_turns):
        out = llm(REACT_PROMPT + scratchpad + f"\nQuestion: {question}")
        if "Final:" in out:                       # model is confident
            return out.split("Final:")[-1].strip()
        tool, raw = parse_action(out)               # -> "web_search", '{"q": "..."}'
        obs = tools[tool](json.loads(raw))          # ACT on the world
        scratchpad += f"{out}\nObservation: {obs}\n"   # feed result back in
    return "no answer"

```

### ② Multi-Agent Orchestration

Split the work across specialised agents that hand off to each other — a **planner** decomposes the goal, **workers** execute steps in parallel, and a **critic** verifies before anything ships.

```
flowchart LR
    PL["🗺 Planner<br/>decompose goal"] --> WA["⚙ Worker A<br/>tool calls"]
    PL --> WB["⚙ Worker B<br/>tool calls"]
    WA --> CR["🔍 Critic<br/>verify result"]
    WB --> CR
    CR --> DN["✅ Done<br/>or replan"]
    CR -. "↺ replan on failure" .-> PL

```

### ③ Stateful Graphs (LangGraph-style)

Model the workflow as a graph of nodes and conditional edges, so the agent can loop, branch, and replan **deterministically** — much easier to test and observe than free-form prompting.

```
flowchart LR
    START(["Entry"]) --> PLAN["plan<br/>planner_node"]
    PLAN --> ACT["act<br/>executor_node"]
    ACT -- "plan not empty" --> ACT
    ACT -- "plan empty" --> REV["review<br/>critic_node"]
    REV -- "result != 'ok'" --> PLAN
    REV -- "result == 'ok'" --> END(["END"])

```

```
from langgraph.graph import StateGraph, END

class State(TypedDict):
    goal: str
    plan: list
    result: str

g = StateGraph(State)
g.add_node("plan",   planner_node)      # break goal into steps
g.add_node("act",    executor_node)     # run tools for each step
g.add_node("review", critic_node)       # verify the result

g.set_entry_point("plan")
g.add_edge("plan", "act")
g.add_conditional_edges(                         # loop until plan empty
    "act", lambda s: "review" if s["plan"] == [] else "act")
g.add_conditional_edges(                         # replan on failure
    "review", lambda s: END if s["result"] == "ok" else "plan")

app = g.compile()
app.invoke({"goal": "Reconcile Q2 invoices", "plan": [], "result": ""})

```

### Pattern Trade-Off Comparison

| Pattern | Best for | Trade-off | 
| ----- | ----- | ----- | 
| **ReAct** | Quick single-agent tasks, prototypes | **Less deterministic** — relies on prompt format | 
| **Multi-agent** | Complex goals needing specialisation + review | **More tokens** & coordination cost | 
| **State graph** | Production workflows that must be testable | **Explicit** — more upfront wiring | 

## 10 · Demo: A RAG-Backed Agent in Python

Putting it together — a conversational agent that answers questions from **your own documents** by giving it a **retrieval tool** over a vector store. It reuses the exact `Agent` class from Section 06.

### RAG-Backed Agent Flow

```
flowchart LR
    subgraph BUILD["1. Build-Time Indexing"]
        direction LR
        PDF["📄 delhi_tourism.pdf"] --> SPL["Split Chunks<br/>size=800, overlap=120"] --> EMB["Embed & Store<br/>VectorStore"]
    end

    subgraph RUNTIME["2. Runtime Agent Loop"]
        direction LR
        Q["User Question"] --> AG["🤖 travel_buddy<br/>ChatModel + ConversationMemory"]
        AG -- "retrieve(query)" --> RET["🔍 Similarity Search<br/>k=4"]
        RET -- "top-k chunks" --> AG
        AG --> ANS["Grounded Answer"]
    end

    EMB -.-> RET

```

### `travel_buddy.py` — A Grounded RAG Agent

```
# 1. INDEX — embed documents into a vector store (one-time, build step)
docs   = load_pdf("delhi_tourism.pdf")
chunks = split(docs, size=800, overlap=120)
store  = VectorStore.from_texts(chunks, embedder=Embeddings("text-embedding-3-small"))

# 2. RETRIEVAL TOOL — the agent's grounded-knowledge tool
def retrieve(args):
    hits = store.similarity_search(args["query"], k=4)
    return "\n".join(h.text for h in hits)

# 3. AGENT — reuse the Agent class from section 06
travel_buddy = Agent(
    llm=ChatModel("gpt-4o"),
    tools=[Tool("retrieve", "Look up Delhi / Agra travel facts", retrieve)],
    memory=ConversationMemory(),
)

travel_buddy.run("What are the top attractions in Delhi?")
# -> retrieve(query="top attractions in Delhi")
# -> "Jama Masjid, Humayun's Tomb, Qutb Minar, Safdarjung's Tomb ..."

```

### How It Works

1. **Index — embed your docs once**: Load the PDF, split into overlapping chunks, embed each chunk, and store the vectors. This is the build-time RAG step.

2. **Expose a retrieval tool**: Wrap a similarity search in a `Tool` so the agent can fetch grounded facts on demand instead of hallucinating.

3. **Reason & ground the answer**: On a question, the LLM calls `retrieve`, reads the top-k chunks, and composes an answer cited to your source.

4. **Remember the conversation**: `ConversationMemory` keeps prior turns so follow-up questions stay in context.

> The real power of agentic tools goes **far beyond** answering questions — they take action.

* **Send an email to the team**: Composes and sends it through the mail tool.

* **Schedule a meeting next Friday**: Books the calendar slot and invites attendees.

* **Create a Jira / ServiceNow ticket**: Files the ticket with the right fields populated.

* **Spin up or shut down a VM**: Calls the cloud API to provision or stop the instance.

## 11 · Why the Buzz — and What's Next

Agentic AI moves us from **reactive** systems to **proactive**, intelligent assistants capable of complex reasoning and autonomous action.

### Organizational Benefits

* **Operational efficiency**: Automates whole workflows, not just single answers.

* **Less repetitive work**: Reduces human intervention on routine tasks.

* **Better decisions**: Enhances decision-making with data + reasoning.

* **Scalable problem-solving**: Handles many problems in parallel, around the clock.

* **Continuous improvement**: Learns and gets better with every interaction.

### Keep in Mind

* **Autonomy needs guardrails**: Agents that take real actions need approvals, limits, and audit trails — especially for irreversible operations.

* **Tool & data quality matters**: An agent is only as good as the tools and knowledge it can reach. Garbage in, confident-but-wrong out.

* **Observability is essential**: You must be able to trace what the agent perceived, why it reasoned a certain way, and what it did.

> **The takeaway:** Agentic AI = Perceive → Reason → Act → Learn, wired to real tools and memory. Generative AI gave machines the ability to *create*. Agentic AI gives them the ability to *get things done* — autonomously, across systems, improving as they go.

*Agentic AI — A Visual Deep Dive · a developer-focused educational summary. Code samples are illustrative pseudocode meant to teach the patterns, not production-ready libraries.*