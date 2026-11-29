# MCP — Model Context Protocol (Zero to Hero)

> The **Model Context Protocol** — Anthropic's open standard for plugging LLMs into the real world. One protocol replaces every bespoke tool integration. From the N×M problem to a working Claude Desktop server, end-to-end and visualised.

| Roles (Host · Client · Server) | Server Primitives | Client Features | Transport | Spec Revision |
| :---: | :---: | :---: | :---: | :---: |
| **3** | **3** | **2** | **JSON-RPC 2.0** | **2024-11** |

---

## 01. Why MCP Exists

Every AI app needs the same things — files, databases, APIs, memory. Before MCP, every team rebuilt those integrations from scratch in incompatible ways. MCP is the USB-C port for AI: one connector, every device.

### The Four Pain Points MCP Was Built to Fix

1. **Fragmented integrations:** Every AI client (Cursor, Claude Desktop, VS Code) wrote a custom connector for every tool. Same logic, rebuilt N times.
2. **The N × M problem:** N clients × M tools = N×M custom integrations to write and maintain. A 10×50 ecosystem means 500 bespoke connectors.
3. **Inconsistent context plumbing:** Each team invented its own prompt format, tool-call schema, and auth flow. Nothing was portable across apps.
4. **Stateless tool binding:** LangChain-style `bind_tools()` re-declares tools per session. No central registry, no shared lifecycle, no discoverability.

### Before MCP vs. With MCP — The Integration Math

| Before MCP — The N × M Tangle | With MCP — The N + M Plug-and-Play |
| :--- | :--- |
| Each AI app implements its own GitHub, Slack, and Postgres connectors. | Each tool ships **one** MCP server, usable by every MCP-compatible client. |
| Tool authors must ship a different SDK for every client. | Each AI app implements **one** MCP client, usable with every MCP server. |
| Changing one API breaks dozens of bespoke clients. | 10 clients + 50 tools = **60** implementations — and they all interoperate. |
| No standard for auth, schema discovery, or capability negotiation. | JSON-RPC 2.0 + capability negotiation = standard discovery. |
| Adding a new tool to your IDE means waiting for the IDE vendor to ship support. | OAuth 2.0 (remote servers) = standard auth. |
| 10 clients × 50 tools = **500** hand-written integrations. | Build once, adopted everywhere — like LSP did for IDEs and programming languages. |

> **Core Insight — MCP = LSP for AI agents:** The Language Server Protocol let one Python plugin work in VS Code, Vim, Emacs, and JetBrains — instead of N editors × M languages. MCP does the exact same trick for AI: one Slack MCP server works in Claude Desktop, Cursor, Windsurf, Cline, Goose, and any future client.

---

## 02. What Is MCP, Really?

Three words doing three jobs. **Model** is the LLM. **Context** is everything outside the model's training data. **Protocol** is the standardised JSON-RPC 2.0 conversation that bridges them. Released by Anthropic in November 2024 (designed by Mahesh Murag); fully implemented as Python and TypeScript SDKs; supported by Cursor, Windsurf, Cline, Claude Desktop, Claude Code, and a growing list of agents.

### The Three Words — Unpacked

| Word | Role | Explanation |
| :--- | :--- | :--- |
| **Model** | The LLM at the heart | GPT, Claude, Llama, DeepSeek — whatever reasoning engine drives your app. Boxed in by training-cutoff knowledge and a finite context window. |
| **Context** | Everything outside the weights | Files, database rows, API responses, user preferences, conversation history, RAG retrievals. Generative AI quality is bounded almost entirely by context management. |
| **Protocol** | JSON-RPC 2.0 over stdio / HTTP+SSE | The standardised conversation defining how a client lists tools, calls them, subscribes to changes, and negotiates capabilities — once, for the entire ecosystem. |

> **Anthropic's one-liner:** *"A USB-C port for AI applications."* HTTP standardised browsers↔servers; LSP standardised editors↔language tooling; MCP standardises AI apps↔external data and tools.

### Why "Context" Is the Whole Game

Out of the box, every generative model is limited by its **pre-training cutoff**, its **token window**, and its **conversation history**.

- **Where context comes from by modality:**
  - **Text models** (GPT, Claude, Llama) — prompt, token window, chat history, RAG.
  - **Image / multimodal** (DALL·E, Gemini) — text description + visual reference.
  - **Code models** (Codex, DeepSeek-Coder) — surrounding code, language syntax, API docs.
  - **Speech / audio** (Whisper, AudioPaLM) — prior audio segments, acoustic features.
- **Why agents make context dynamic:** Agents don't get one fixed prompt — they decide *at runtime* what context they need, search data sources, request specific records, and chain follow-up calls. MCP is the standard wire they speak.

### What MCP Standardises

- **Sharing context with the model (`resources/*`):** Application-driven. Servers expose data addressable by URI (files, DB schemas, wiki pages, API responses).
- **Exposing tools to AI systems (`tools/*`):** Model-controlled. Servers publish named functions with JSON-Schema; discovery (`tools/list`), invocation (`tools/call`), and change notifications are standardised.
- **Building composable workflows (`prompts/*`):** User-controlled. Servers ship pre-baked prompt templates (typically slash-commands) that users explicitly pick.

### The Four MCP Roles: Host → Client → Server → Primitive

```mermaid
flowchart LR
    H["HOST<br/>AI app the user opens<br/>(Claude Desktop · Cursor · IDE)"]
    C["CLIENT<br/>1 client ↔ 1 server<br/>JSON-RPC session, isolated"]
    S["SERVER<br/>One capability wrapped<br/>(filesystem · Git · DB · Slack)"]
    P["PRIMITIVE<br/>tool / resource / prompt<br/>What the server actually offers"]

    H --> C --> S --> P
```

*Client-host-server architecture — stateful sessions over JSON-RPC 2.0. One host can spawn many clients; each client connects to exactly one server; servers stay isolated from each other.*

### Stateful Sessions & Capability Negotiation

- **Three JSON-RPC 2.0 message types:**
  - **Requests:** Bidirectional, expect a response (e.g., `tools/call`).
  - **Responses:** Success result *or* structured error, matched by ID.
  - **Notifications:** Fire-and-forget, no response (e.g., `notifications/tools/list_changed`).
- **Capability negotiation upfront:** On `initialize`, client and server both declare what they support (Server: `tools`, `resources` with `subscribe`/`listChanged`, `prompts`; Client: `sampling`, `roots`). Nothing is invoked unless both sides agreed.

### Four Design Principles

1. **Servers should be trivial to build:** One async function + decorator = a working server. Hosts carry the orchestration weight.
2. **Servers should be highly composable:** Each server owns one focused capability. Many small servers > one giant one.
3. **Servers can't see the whole conversation:** Hard isolation. A server gets only the slice it needs; full conversation history stays in the host.
4. **Features can grow progressively:** Core protocol is intentionally small; optional capabilities are negotiated, not assumed.

### Where MCP Is Heading

- **Remote servers + OAuth 2.0:** Servers hosted on public URLs over HTTP+SSE, secured with OAuth 2.0 handshake.
- **MCP Registry:** Central discoverable index of verified MCP servers (capabilities, versions, trust signals).
- **Self-evolving agents:** Agents encounter a task they can't do, search the registry, install the missing server, and proceed.

---

## 03. MCP in Plain English

### The 30-Second Restaurant Analogy

- **You sit at a table (the Host):** The AI app you actually use (Claude Desktop, Cursor, Windsurf). It owns the conversation, the screen, and the user's trust.
- **A waiter walks to each kitchen (a Client):** A tiny connector the Host spawns — one per kitchen (strict 1-to-1).
- **The kitchen prepares the dish (a Server):** A small program wrapping *one* capability (filesystem, GitHub, Slack, Postgres, Jira), writable in ~30 lines of Python or TypeScript.
- **The menu items (Tools, Resources, Prompts):** Tools = actions to *run*; Resources = data to *read*; Prompts = templates the *user* picks.

### One Picture — The Four Roles Together

```mermaid
flowchart LR
    subgraph Host["HOST APP — e.g. Claude Desktop (owns LLM, user, consent UI, full history)"]
        User["User<br/>types prompts"]
        LLM["LLM<br/>picks tools to call"]
        C1["Client 1 → fs"]
        C2["Client 2 → git"]
        C3["Client 3 → slack"]
        User --> LLM
        LLM --> C1
        LLM --> C2
        LLM --> C3
    end

    S1["MCP Server: filesystem<br/>tools: read_file · write_file · list_dir<br/>resources: file://...<br/>(local over stdio)"]
    S2["MCP Server: git / GitHub<br/>tools: list_issues · create_pr · search_code<br/>resources: repo://owner/name/file.md<br/>(HTTP+SSE, OAuth)"]
    S3["MCP Server: Slack<br/>tools: post_message · search_channel · list_users<br/>prompts: /summarize-thread<br/>(remote, OAuth 2.0)"]

    C1 -- "JSON-RPC 2.0 (1:1)" --> S1
    C2 -- "JSON-RPC 2.0 (1:1)" --> S2
    C3 -- "JSON-RPC 2.0 (1:1)" --> S3
```

### Walking Through One Real Interaction

1. **You launch Claude Desktop (Host boots up):** Reads config, spawns **two Clients** (filesystem + GitHub), each runs an `initialize` handshake.
2. **Clients ask each Server "what can you do?":** Each Server replies with capabilities + JSON schemas (`read_file`, `list_dir`, `list_issues`, `create_pr`).
3. **You ask:** *"Summarise the open issues in my repo and draft a release note."* The LLM emits a `tools/call` for `list_issues` through the GitHub Client.
4. **The Host pops a consent UI:** You inspect the tool and arguments and click **Approve**.
5. **Server executes and returns structured result:** GitHub server calls the GitHub API, returns the issues, and the LLM drafts the release note.

---

## 04. MCP vs. RAG vs. Tool Binding

RAG fetches text. Tool binding wires one agent to one tool. MCP is the wiring standard that lets *any* agent talk to *any* tool or data source without bespoke code.

### Evolution of LLM ↔ Tool Integration

```mermaid
flowchart TB
    subgraph S1["1. Standalone LLM"]
        L1["LLM<br/>Frozen weights only<br/>No external access"]
    end

    subgraph S2["2. Tool Binding (LangChain)"]
        L2["LLM + bind_tools()<br/>Stateless, per-agent"]
        T1["search"]
        T2["calc"]
        T3["db"]
        L2 --- T1
        L2 --- T2
        L2 --- T3
    end

    subgraph S3["3. MCP — Standard Wire (Stateful, App-Wide, Swappable)"]
        H3["Host (Claude / Cursor / VS Code)"]
        Proto["MCP — JSON-RPC 2.0"]
        F3["files server"]
        G3["github server"]
        SL3["slack server"]
        PG3["postgres server"]
        H3 --> Proto
        Proto --> F3
        Proto --> G3
        Proto --> SL3
        Proto --> PG3
    end

    S1 -- "protocol standardisation" --> S2 -- "protocol standardisation" --> S3
```

- **Before (N × M integrations):** 10 clients × 50 tools = 500 bespoke connectors. Every tool change ripples to every client.
- **After (N + M implementations):** 10 clients + 50 tools = 60 implementations. Any client × any server, plug-and-play.

### Comparison Table

| Dimension | RAG | Tool Binding | MCP |
| :--- | :--- | :--- | :--- |
| **Primary purpose** | Inject text context | Let LLM call functions | Standardise both context + actions |
| **Scope** | Per app | Per agent / session | Whole AI ecosystem |
| **Direction** | One-shot retrieval | One-shot call | Bidirectional + stateful |
| **Discoverability** | None | Hard-coded list | Capability negotiation |
| **Swap data source** | Edit app code | Edit binding | Swap server, app untouched |
| **Memory across sessions** | No | No | Yes (stateful sessions) |
| **Multi-app reuse** | No | No | Yes — one server, many clients |

---

## 05. Architecture — Host · Client · Server

MCP uses a three-role topology with strong isolation. One **host** process manages many **clients**, each holding a 1-to-1 session with a single **server**. The host is the trust boundary.

```mermaid
flowchart TB
    subgraph Host["HOST PROCESS (Claude Desktop · Cursor · VS Code · Cline · custom agent)"]
        LLM["LLM<br/>Reasoning + sampling<br/>Context aggregation"]
        CA["Client A<br/>1 session, 1 server<br/>isolated state"]
        CB["Client B<br/>1 session, 1 server<br/>isolated state"]
        CC["Client C<br/>1 session, 1 server<br/>isolated state"]
        LLM --> CA
        LLM --> CB
        LLM --> CC
    end

    SA["Filesystem Server<br/>Tools: read, write, search<br/>Resources: file://*<br/>local subprocess · stdio"]
    SB["GitHub Server<br/>Tools: create-issue, PR<br/>Resources: repo files<br/>remote service · HTTP+SSE, OAuth 2.0"]
    SC["Postgres Server<br/>Tools: query, schema<br/>Resources: tables, views<br/>local subprocess · stdio"]

    CA -- "JSON-RPC 2.0 (1:1)" --> SA
    CB -- "JSON-RPC 2.0 (1:1)" --> SB
    CC -- "JSON-RPC 2.0 (1:1)" --> SC
```

> **Trust boundary:** The host enforces user consent, isolates servers from each other, and keeps the full chat history private. A GitHub server never sees your Slack messages; a Postgres server never sees your filesystem reads.

---

## 06. The Three Server Primitives

Every MCP server exposes some combination of **Tools**, **Resources**, and **Prompts**. Each has a different *controller* — that's the key distinction.

| Primitive | Controller | Purpose & Protocol Methods | Examples |
| :--- | :--- | :--- | :--- |
| **Tools** | **Model-controlled** | Executable functions with JSON-schema inputs (`tools/list`, `tools/call`, `tools.listChanged`). Host enforces user consent. | `create_issue`, `send_email`, `run_query` |
| **Resources** | **Application-controlled** | Read-only data with stable URIs (`resources/list`, `resources/read`, optional `subscribe`). Host UI decides how to surface them. | `file:///x`, `postgres://t/users`, schemas, log tails |
| **Prompts** | **User-controlled** | Parametrised prompt templates (`prompts/list`, `prompts/get`), typically surfaced as `/slash-commands`. | `/explain-code`, `/summarise-pr`, `/triage-bug` |

---

## 07. Client Features — Roots & Sampling

Clients can also expose capabilities back to servers:

- **Roots (`roots/list`, `roots/list_changed`):** `file://` URIs the server is allowed to operate within (e.g., `{ uri: "file:///path", name?: "Project" }`). Acts as a hard filesystem boundary.
- **Sampling (`sampling/createMessage`):** A server asks the client to run an LLM completion on its behalf. The client approves the prompt and model, keeping API keys strictly inside the host while enabling recursive agentic behaviour.
- **Composability:** Client/server is a *logical* role — any node can be both a server to its caller and a host to downstream servers (e.g., `orchestrator -> researcher -> fact-checker`).

---

## 08. Lifecycle & JSON-RPC Messages

Every MCP session goes through three phases — **Initialize**, **Operate**, and **Shutdown** — exchanging **Requests**, **Responses**, and **Notifications**.

### Session Lifecycle Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Server

    Note over Client,Server: Phase 1 — INITIALIZE
    Client->>Server: initialize(version, capabilities, clientInfo)
    Server-->>Client: result(version, capabilities, serverInfo)
    Client--)Server: notifications/initialized (no response expected)

    Note over Client,Server: Phase 2 — OPERATE
    Client->>Server: tools/list
    Server-->>Client: [ get_docs, search_web, ... ]
    Client->>Server: tools/call(name=get_docs, args={query, library})
    Server-->>Client: CallToolResult { content, isError }

    Note over Client,Server: Phase 3 — SHUTDOWN
    Client--)Server: close stdin (stdio) / close HTTP conn (remote)
```

### The Three JSON-RPC 2.0 Message Shapes

**1. Request** *(bidirectional, expects a response)*:

```json
// client -> server
{
  "jsonrpc": "2.0",
  "id": 42,
  "method": "tools/call",
  "params": {
    "name": "get_docs",
    "arguments": {
      "query": "Chroma DB",
      "library": "langchain"
    }
  }
}
```

**2. Response** *(result or error, matches request id)*:

```json
// server -> client
{
  "jsonrpc": "2.0",
  "id": 42,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Chroma is a vector DB..."
      }
    ],
    "isError": false
  }
}
```

**3. Notification** *(one-way, no id, no response)*:

```json
// either direction
{
  "jsonrpc": "2.0",
  "method": "notifications/tools/list_changed"
}

// client tells server it is ready
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

---

## 09. Real Example — Claude Desktop + Filesystem MCP

Drop the pre-built filesystem server into Claude Desktop with zero code:

1. **Install Claude Desktop & Node.js:** Confirm Node is on PATH (`node --version` → `v20.11.0`).
2. **Enable Developer Mode:** Claude menu → **Help** → **Enable Developer Mode**.
3. **Edit `claude_desktop_config.json`:** Settings → Developer → **Edit Config**:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "C:\\Users\\username\\Desktop",
        "C:\\Users\\username\\Downloads"
      ]
    }
  }
}
```

4. **Restart Claude Desktop:** Claude launches the server as a child process over **stdio**. A hammer icon indicates registered tools (`[ read_file, write_file, move_file, search_files, list_directory, ... ]`).
5. **Try it:**
   - *"Write a haiku about coffee and save it to my Desktop as coffee.txt"* → `[tool: write_file]` → Approve → Saved.
   - *"Move every .png on my Desktop to a new folder 'Images'"* → `[tool: list_directory + move_file ×N]` → Approve → Done.

---

## 10. Composability & Self-Evolving Agents

Two features turn MCP from tool plumbing into an agent ecosystem: **composable agents** (dual-role nodes) and the **MCP Registry** (runtime discovery).

```mermaid
flowchart LR
    U["User<br/>'fix the bug...'"]
    Orch["Orchestrator<br/>Host AND Server<br/>(dual role)"]

    R["Research Agent<br/>server + client"]
    C["Coding Agent<br/>server + client"]
    F["Fact-checker<br/>server + client"]

    WS["web-search"]
    FS["filesystem"]
    GH["github"]
    GR["grafana"]
    SN["snowflake"]

    Reg["MCP Registry (coming)<br/>discover · verify · version<br/>'find me an official Grafana server'"]

    U --> Orch
    Orch --> R
    Orch --> C
    Orch --> F

    R --> WS
    C --> FS
    C --> GH
    F --> GR
    F --> SN

    F -. "runtime lookup" .-> Reg
```

- **Composability:** An orchestrator looks like a server to its caller and a host to its sub-agents; sampling lets sub-agents borrow the parent's LLM with zero downstream API keys.
- **Self-evolving agents:** Agents encounter an unknown system, query the MCP Registry (or an enterprise private allowlisted registry), discover the official server, and connect.

---

## 11. WebMCP — MCP for the Browser

Standardised as a W3C Draft Community Group Report (2026-02-10; behind a flag in Chrome 146 Canary), WebMCP lets websites declare callable tools directly inside the browser through `navigator.modelContext` — no server process or JSON-RPC wire required.

### Why WebMCP Exists: Replacing Screenshot & DOM Scraping

| Screenshot Approach | DOM Parsing Approach | WebMCP Inversion |
| :--- | :--- | :--- |
| Vision model guesses buttons by pixels; breaks on CSS animations/modals; high token cost & multi-second latency. | Slurps thousands of layout-only SPA nodes (`.css-1a2b3c`); DOM describes presentation, not capabilities. | Website explicitly declares its tools, JSON schemas, and execution handlers directly to the browser. |

### Dual-Layer Web Architecture

```mermaid
flowchart TB
    subgraph Human["HUMAN LAYER — unchanged"]
        HU["User"] --> UI["Visual Interface"] --> HTML["HTML · CSS · JS · clicks"] --> Logic["App Logic<br/>(fetchProduct, addItemToCart...)"]
    end

    subgraph Browser["BROWSER — Chrome 146+ (WebMCP Mediator)"]
        MC["navigator.modelContext<br/>tool registration + discovery"]
        Consent["Permission & Consent<br/>human-in-the-loop per call"]
        Sec["Security Boundary<br/>HTTPS · same-origin · CSP · session inheritance"]
    end

    subgraph Machine["MACHINE LAYER — schema-driven · agent-native"]
        Agent["AI Agent<br/>in / next to browser"]
        Schema["Tool Contracts (JSON Schema)<br/>name · desc · inputSchema"]
        Decl["Declarative API<br/>&lt;form toolname=...&gt;"]
        Imp["Imperative API<br/>registerTool({...})"]
    end

    UI --> Browser
    Logic -.-> Browser
    Schema --> MC
    Imp --> Sec
    Decl --> Consent
```

*Same app logic powers both layers — humans click buttons, agents call tools.*

### Two APIs: Declarative vs. Imperative

**1. Declarative API (HTML `<form>` attributes: `toolname`, `tooldescription`, optional `toolautosubmit`; server checks `SubmitEvent.agentInvoked`):**

```html
<form toolname="searchFlights"
      tooldescription="Search for flights between two airports.">
  <input name="origin"      pattern="[A-Z]{3}" required>
  <input name="destination" pattern="[A-Z]{3}" required>
  <input name="date"        type="date"          required>
  <input name="passengers"  type="number" min="1" max="9">
  <button type="submit">Search Flights</button>
</form>
```

**2. Imperative API (`navigator.modelContext.registerTool()` / `provideContext()` — HTTPS only, page-scoped):**

```javascript
if ('modelContext' in navigator) {
  navigator.modelContext.registerTool({
    name: "addToCart",
    description: "Add a product to the cart by SKU.",
    inputSchema: {
      type: "object",
      properties: {
        sku:      { type: "string" },
        quantity: { type: "integer", minimum: 1, maximum: 99 }
      },
      required: ["sku", "quantity"]
    },
    execute: async (params) => {
      const product = await fetchProduct(params.sku);
      const r = await addItemToCart(product.id, params.quantity);
      return { type: "text",
               text: JSON.stringify({ success: true, cartTotal: r.total }) };
    }
  });
}
```

### WebMCP End-to-End Interaction Sequence

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Browser
    participant Page as Web Page

    Note over User,Page: 1. Page loads
    Page->>Browser: registerTool(...) xN

    Note over User,Page: 2. User asks agent
    User->>Agent: "book a table at a Japanese spot Fri 8 PM"
    Agent->>Browser: listTools()
    Browser-->>Agent: [ search_restaurants, submit_booking, ... ] + schemas

    Note over User,Page: 3. Security checkpoint
    Agent->>Browser: executeTool("submit_booking", {...})
    Browser->>User: Permission prompt — user must consent

    Note over User,Page: 4. Execute + return
    Browser->>Page: execute() handler runs in page context
    Page-->>Agent: { confirmed: true, referenceId: "UL-2094" }
```

### Security Model & MCP vs. WebMCP

- **Boundary 1 (Registration):** HTTPS-only, same-origin policy, and CSP enforcement.
- **Boundary 2 (Invocation):** Per-call human-in-the-loop consent, `SubmitEvent.agentInvoked`, read-only hints, and inherited browser session (no OAuth needed between agent and site). Registering tools *is* the AI safety policy — unregistered actions don't exist on the agent surface, mitigating the "deadly triad" (simultaneous banking, email, and social tab access).

| Dimension | MCP — Anthropic (2024) | WebMCP — W3C (2026) |
| :--- | :--- | :--- |
| **Scope** | Desktop / server / IDE tools | Browser tab, in-page tools |
| **Transport** | JSON-RPC 2.0 over stdio / HTTP+SSE | Browser-native API — no wire protocol |
| **Hosting** | Separate server process (Python / Node) | Just JavaScript on the page |
| **Auth** | OAuth 2.0 for remote servers | Inherits user's browser session |
| **Discovery** | `tools/list` after init | `navigator.modelContext` on page load |
| **Lifespan** | For session duration | Per-page — navigation clears tools |
| **Consent** | Per host UX (Claude Desktop prompts) | Browser-mediated, per invocation |
| **Status** | Production · spec 2024-11-05 | W3C Draft CG Report · Chrome 146 Canary |

### Getting Started & Known Limitations (Feb 2026)

1. Enable `"WebMCP for testing"` in `chrome://flags` on Chrome Canary.
2. Install the **Model Context Tool Inspector** extension.
3. Feature-detect and register a tool:

```javascript
if ('modelContext' in navigator) {
  navigator.modelContext.registerTool({
    name: "addTask",
    description: "Create a new task with optional priority.",
    inputSchema: {
      type: "object",
      properties: {
        description: { type: "string" },
        priority:    { type: "string", enum: ["low", "medium", "high"] }
      },
      required: ["description"]
    },
    execute: async ({ description, priority = "medium" }) => {
      const task = addTaskToStore({ description, priority });
      updateTaskListUI();
      return { type: "text", text: JSON.stringify({ success: true, task }) };
    }
  });
}
```

- **Known limitations:** Discovery requires navigation (`.well-known/webmcp` on roadmap); client-side JS only; single-tab scope cleared on navigation; evolving draft API; Chrome Canary only; use MCP-B polyfill for broader support.

---

## 12. Security & Trust

MCP servers execute arbitrary code on your behalf. Four core trust principles apply:

1. **User consent & control:** Every data access and tool invocation requires explicit user approval surfaced in plain language.
2. **Data privacy:** Host never transmits resource data elsewhere without consent; servers see only their slice of context.
3. **Tool safety:** Tools = arbitrary code execution. Treat unknown servers like running untrusted scripts.
4. **Sampling controls:** User/client approves the prompt, model, and returned output when a server requests an LLM call.

> **Three commandments before installing any MCP server:** (1) Read the source or stick to official `@modelcontextprotocol/*` and verified vendor servers. (2) Scope filesystem roots tightly — never expose `/` or `C:\`. (3) Use OAuth 2.0 for remote servers; never paste long-lived API keys into untrusted configs.

---

## 13. Production Pitfalls

| Pitfall | Why It Breaks | Fix |
| :--- | :--- | :--- |
| **Tool description rot** | Vague descriptions cause wrong tool selection and silent quality loss. | Write `USE FOR` / `DO NOT USE FOR` sections, include 3–4 example queries, test routing. |
| **Returning too much text** | 50 KB per call burns the context window in 3 calls. | Truncate to ~4–8 KB, paginate, return summaries with optional "fetch full". |
| **No timeouts on remote calls** | Slow upstream APIs block the tool call with opaque failures. | Wrap HTTP calls in `httpx` timeouts; return structured errors with `isError: true`. |
| **Secrets in config files** | Keys in `claude_desktop_config.json` sit in world-readable files. | Use `.env` + `python-dotenv`, OAuth 2.0 for remote servers, never commit configs. |
| **Forgetting capability negotiation** | Calling `resources/subscribe` when unsupported fails at runtime. | Always inspect the `initialize` response capabilities map first. |
| **Servers reading whole conversation** | Breaks isolation and leaks data across boundaries. | Let the host curate context; expose server state via Resources. |
| **One mega-server with 50 tools** | LLM routing degrades rapidly past ~15–20 tools. | Split by domain — one server per logical capability area. |
| **No version pinning** | `npx -y @modelcontextprotocol/server-filesystem` pulls breaking updates silently. | Pin exact versions (`@1.2.3`) in production configs. |

---

## 14. What's Next — The 2026-07-28 Release Candidate

The 2026-07-28 RC makes MCP **stateless at the protocol layer**, pushing state, capabilities, authorisation, and observability into explicit, visible primitives.

### Before RC vs. After RC — Where State Lives

```mermaid
flowchart TB
    subgraph Before["BEFORE — Sticky Mcp-Session-Id"]
        C1["Client"] --> LB1["Load Balancer<br/>(must be sticky-aware)"]
        LB1 --> SA1["Server A (holds session 7af2)<br/>Breaks if request hits Server B"]
    end

    subgraph After["AFTER — Self-Contained Stateless Requests"]
        C2["Client"] --> LB2["Any HTTP Load Balancer<br/>(Mcp-Method / Mcp-Name headers)"]
        LB2 --> SA2["Server A"]
        LB2 --> SB2["Server B"]
        LB2 --> SC2["Server C"]
    end
```

*After RC: any instance handles any request; protocol version and capabilities travel per request; scales like standard HTTP.*

### Explicit Handles Replace Hidden Session State

```json
// step 1 — server returns an explicit handle
{ "basket_id": "bkt_123" }

// step 2 — model passes it back; any server instance can serve this
{ "basket_id": "bkt_123", "item_id": "sku_456" }
```

### Extensions Framework & Official Extensions

- **Extensions framework:** Reverse-DNS IDs, dedicated `ext-*` repos, independent versioning negotiated during `initialize`.
- **MCP Apps (1st official extension):** Servers ship interactive HTML UIs rendered in a sandboxed iframe; clicks route back through MCP JSON-RPC with standard audit and consent.
- **Tasks (2nd official extension):** Server-directed handles for long-running work (`tasks/get`, `tasks/update`, `tasks/cancel`; `tasks/list` intentionally removed because stateless servers lack safe session scoping).

### Deprecations (12-Month Minimum Window Before Removal)

| Deprecated Feature | Why | New Direction |
| :--- | :--- | :--- |
| **Roots** | Workspace scoping bled into the protocol | Tool parameters · resource URIs · server config |
| **Sampling** | Model access overlapped with provider APIs | Direct LLM provider integration |
| **Logging** | Distributed-systems observability is a solved problem | `stderr` for stdio · **OpenTelemetry** for structured traces |

### Other RC Changes & 6-Step Migration Checklist

- **Authorization tightening:** Clients must validate issuer; credentials bound to issuing AS; clarified multi-server token refresh; explicit localhost-redirect for desktop/CLI clients.
- **Full JSON Schema 2020-12:** Composition, conditionals, `$ref` for inputs (with bounded validation); unrestricted output schemas (`structuredContent`).
- **Governance + conformance:** `Active -> Deprecated -> Removed` (min 12 months); Standards-Track SEPs require conformance tests to reach `Final`.

**6-Step Migration Checklist:**
1. **Probe statelessness:** Send `tools/call` behind a round-robin LB to uncover hidden session dependencies.
2. **Inventory cross-call state:** Convert repo paths, browser sessions, envs, and task IDs into explicit, expirable handles.
3. **Plan migration off Roots, Sampling, Logging:** Move workspace scope to tool inputs, LLM calls to provider APIs, telemetry to OpenTelemetry.
4. **Audit authorisation flows:** Verify issuer validation, credential binding, token refresh, and localhost redirects.
5. **Tighten tool schemas:** Adopt JSON Schema 2020-12 while capping external `$ref` recursion.
6. **Feed edge cases back to the spec repo:** Report real-world friction to the official spec repository and Working Group Discord before finalisation.
