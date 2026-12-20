# Engineering Learning Hub — System Design & Applied AI

**Author:** [Mayank Ramani](https://www.linkedin.com/in/mayankramani287)

A unified, two-track learning hub covering **Distributed System Design** and **Applied AI Engineering**. All 23 Markdown guides live in the **same directory** as this `README.md` and include Mermaid architecture, sequence, and decision diagrams.

**Companion Interactive Website:** https://mayankramani.github.io/AI

**Agent Skills & Harness Learning Path:** [Open the four-part visual guide](https://mayankramani.github.io/AI/pages/AI/agent-skills-learning-path.html) for the beginner-focused pages, interactive flows, and full source content.

## Website styles and validation

The HTML guides share `pages/shared.css` and `pages/navigation.js`. Page-only styles live in adjacent `*.page.css` files; extracted one-off presentation rules are centralized in `pages/inline-styles.css`. The older top-level AI guide URLs remain available and redirect to their maintained versions under `pages/AI/`.

Run `python3 scripts/validate_site.py` before publishing. It checks local links and assets, fragment targets, duplicate IDs and attributes, and basic accessible names for headings, images, links, buttons, and navigation landmarks. The same check runs in GitHub Actions for pushes and pull requests.

For AI-assisted repository work, see [`AGENTS.md`](AGENTS.md) and the reusable [learning-site-maintenance Agent Skill](.github/skills/learning-site-maintenance/SKILL.md).

## Hub Tracks at a Glance

| Track | Guides | Core Domains | Start Here |
| :--- | :---: | :--- | :--- |
| **Track A · System Design & Architecture** | **10** | Streaming (Kafka/RabbitMQ/SQS), E-Commerce Architecture, Microservices, OpenSearch, Micro-Frontends, React Performance, Security & OAuth PKCE | [**Microservices Design Patterns**](microservices-patterns.md) · [**Kafka — Zero to Hero**](kafka-zero-to-hero.md) |
| **Track B · Applied AI Engineering** | **13** | RAG, Knowledge Graphs, Agentic AI, Agentic RAG, MCP & WebMCP, Context Engineering, Harness Engineering, Loop Engineering, AI-Native SDLC, Agent Skills & React Harness Design | [**RAG — Zero to Hero**](rag-zero-to-hero.md) · [**MCP — Zero to Hero**](MCP-zero-to-hero.md) |

---

## Track A · System Design & Architecture (10 Guides)

| # | Guide | Technical Focus |
| :---: | :--- | :--- |
| **1** | [**Kafka — Zero to Hero**](kafka-zero-to-hero.md) | Distributed append-only commit log: 9 core components, partitions & key ordering, consumer groups, replication/ISR, delivery semantics, KRaft vs. ZooKeeper, rebalancing, schema evolution, log compaction, security, and observability. |
| **2** | [**Kafka vs. RabbitMQ vs. SQS**](kafka-vs-rabbitmq-vs-sqs.md) | Messaging trade-offs across three models: distributed log (Kafka), routed broker (RabbitMQ), and managed queue (Amazon SQS), plus a decision tree and combined backbone-to-queue architecture. |
| **3** | [**Microservices Design Patterns**](microservices-patterns.md) | 19 essential patterns across 5 categories: API Gateway, BFF, Service Discovery, Circuit Breaker, Bulkhead, Retry, Saga, Event Sourcing, CQRS, Database per Service, Sharding, Polyglot Persistence, Sidecar, Smart Endpoints/Dumb Pipes, Async Messaging, CDC, Strangler Fig, Shadow Deployment, and Stateless Services. |
| **4** | [**OpenSearch — Zero to Hero**](opensearch-zero-to-hero.md) | Distributed Lucene search & analytics engine: indexes, shards (10–50 GB), replicas, 4 node roles, inverted index vs. SQL, k-NN vector & hybrid search, near real-time translog/refresh/flush, JVM heap vs. OS cache, RAM-resident indexing vs. Redis, and AWS Graviton. |
| **5** | [**High-Throughput E-Commerce System Architecture**](e_commerce_system_architecture.md) | Distributed HLD, Redis atomic inventory reservations, TTL checkout sagas, polyglot persistence, sharding, progressive consistency, resilience, PCI-DSS controls, observability, analytics and flash-sale operations. |
| **6** | [**Micro-Frontends — Zero to Hero**](micro-frontends-zero-to-hero.md) | Vertical domain slicing for UIs: 6 composition patterns (Monorepo, iFrames, Web Components, Module Federation, Client & Server Composition), Build-time vs. Run-time trade-offs, Module Federation step-by-step, strangler migration, and maturity ladder. |
| **7** | [**Cross Micro-Frontend Communication**](micro-frontend-communication.md) | 5 techniques for isolated MFEs to share state (Catalog → Cart): Props, Platform Storage (`localStorage`/`AsyncStorage`), Browser Custom Events, Custom Message Bus, and `postMessage` in iFrames. |
| **8** | [**React — Architecture, Browser & Performance**](react-architecture-performance.md) | Browser-up mental models: Render vs. Commit vs. Paint vs. Effects, 10 core concepts, 6-rung state placement ladder, Core Web Vitals (LCP/INP/CLS), SSR/hydration/SEO/i18n/a11y, 5 interview drills, and a profile-fix-measure lab. |
| **9** | [**Security — Draw the Flows, Defend the Boundaries**](security-identity-flows.md) | AuthN vs. AuthZ, 12-step Browser→BFF→IdP→API sequence, 12 identity concepts (OIDC, JWT validation, JWKS rotation, SAML, BFF sessions), 10 AppSec threats (XSS, CSRF, CORS, SQLi, SSRF, BOLA), 6 trust boundaries + STRIDE, and 5 interview drills. |
| **10** | [**OAuth 2.0 with PKCE**](oauth-pkce-zero-to-hero.md) | RFC 7636 deep dive: confidential vs. public clients, why Implicit failed, authorization-code interception, 7-step PKCE (`code_verifier` + `S256` `code_challenge`) sequence, and OAuth 2.1 production practices. |

### How the System Design Guides Connect

```mermaid
flowchart LR
    subgraph Frontend["Frontend & Edge"]
        MFE["Micro-Frontends"] --> MFEC["Cross-MFE Comm"]        
    end

    subgraph Security["Identity & Security"]
        PKCE["OAuth 2.0 + PKCE"] --> SEC["Security Flows & Boundaries"]
    end

    subgraph Backend["Distributed Backend & Data"]
        MS["Microservices Patterns"] --> MSG["Kafka vs RabbitMQ vs SQS"]
        MSG --> KFK["Apache Kafka"]
        OS["OpenSearch"]
    end
```

---

## Track B · Applied AI Engineering (13 Guides)

| # | Guide | Technical Focus |
| :---: | :--- | :--- |
| **1** | [**RAG — Zero to Hero**](rag-zero-to-hero.md) | Retrieval-Augmented Generation pipeline (ingestion & query), tokenization, embeddings, 4 chunking strategies, 5 Simple RAG flavors (Naive, Hybrid BM25+Vector, Hierarchical, HyDE, Reference-based), vector DBs, 5 reranker families, and OpenSearch semantic caching. |
| **2** | [**Knowledge Graphs — Beginner to Staff Engineer**](knowledge-graph.md) | Entities/triples, TBox/ABox ontologies, Neo4j/Cypher property graphs, RDF/OWL/SPARQL reasoning, hybrid GraphRAG, Knowledge vs. Memory vs. Context graphs, and Netflix's ontology-driven observability case study. |
| **3** | [**Agentic AI — Beyond Generative AI**](AgenticAI.md) | Generative AI vs. Agentic AI vs. AI Agents, agent anatomy (LLM, tools, memory, planning), Perceive→Reason→Act→Learn loop, Python ReAct and RAG agent implementations, workflow patterns, and enterprise demos. |
| **4** | [**Agentic RAG — Zero to Hero**](agentic-rag-zero-to-hero.md) | Autonomous retrieval systems: planning, reflection, tool routing, 4-tier memory stack, 5 workflow patterns, 7 taxonomy archetypes, and a 7-step invoice ADW worked example. |
| **5** | [**MCP — Model Context Protocol (Zero to Hero)**](MCP-zero-to-hero.md) | N+M tool connectivity via Host/Client/Server 1:1 isolation over JSON-RPC 2.0, Tools/Resources/Prompts, Roots & Sampling, session lifecycle, Claude Desktop setup, browser-native WebMCP, security, and the 2026-07-28 stateless RC. |
| **6** | [**Context Engineering — Zero to Hero**](context-engineering-zero-to-hero.md) | Managing finite context windows: context layers, one-shot vs. iterative loops, context rot curves, dynamic retrieval, compaction/summarization, and sub-agent context isolation. |
| **7** | [**Harness Engineering — Zero to Hero**](harness-engineering-zero-to-hero.md) | Engineering the runtime harness (`Model + Harness = Agent`): ReAct loops with stop-hook back-pressure, progressive disclosure, sub-agent firewalls, Ralph loops, and Smart vs. Dumb Zone control. |
| **8** | [**Loop Engineering — Zero to Hero**](loop-engineering-zero-to-hero.md) | Agent, verification, event-driven and hill-climbing loops; retry, plan-execute-verify and explore-narrow patterns; termination, autonomy gates, trade-offs, outcome metrics and a production blueprint. |
| **9** | [**AI-Native SDLC — Zero to Hero**](ai-native-sdlc-zero-to-hero.md) | Bottleneck shifts, committed-artifact loops across 6 SDLC stages, settings precedence, governance ladders, regulated baselines, adoption waves, metrics, and a 12-item self-assessment checklist. |
| **10** | [**Agent Skills, Instruction Files & Progressive Disclosure**](part_1_agent_skills_instructions_progressive_disclosure.md) | Beginner's guide to AGENTS.md vs. SKILL.md, scoped instructions, layered configuration, skill anatomy, task matching and progressive disclosure/token economics. |
| **11** | [**Harness Engineering, Loop Engineering & Sub-Agents**](part_2_harness_engineering_loops_sub_agents.md) | Harness context, memory, skills and control; plan-act-observe-verify loops; guides vs. sensors; hooks; parent/worker boundaries; and delegation decisions. |
| **12** | [**React Project Blueprint: TDD, SDD & AI-Native SDLC**](part_3_react_project_blueprint_tdd_sdd_ai_native_sdlc.md) | A React/Nx repository blueprint connecting architecture rules, durable plans, failing-first tests, automatic quality checks, review handoffs and measurable harness ROI. |
| **13** | [**React Harness Starter Templates**](part_4_react_harness_starter_templates.md) | Copyable AGENTS.md, CLAUDE.md, scoped instructions, component skill, verification script, lifecycle hooks and a practical quick-start checklist. |

### How the Applied AI Guides Connect

```mermaid
flowchart LR
    RAG["1. RAG"] --> ARAG["4. Agentic RAG"]
    KG["2. Knowledge Graphs"] --> ARAG
    AAI["3. Agentic AI"] --> ARAG
    ARAG --> MCP["5. MCP & WebMCP"]
    MCP -. "RAG & KG as MCP Resources/Tools" .-> RAG
    MCP --> CE["6. Context Engineering"] --> HE["7. Harness Engineering"] --> LE["8. Loop Engineering"] --> SDLC["9. AI-Native SDLC"]
    SDLC --> SK["10–13. Agent Skills & Harness Practice"]
```

---

## Recommended Reading Order

1. **System Design Track:** Start with [**Microservices Design Patterns**](microservices-patterns.md) and [**Kafka vs. RabbitMQ vs. SQS**](kafka-vs-rabbitmq-vs-sqs.md) → go deep on [**Kafka**](kafka-zero-to-hero.md) and [**OpenSearch**](opensearch-zero-to-hero.md) → master frontend & security with [**Micro-Frontends**](micro-frontends-zero-to-hero.md), [**React Performance**](react-architecture-performance.md), [**OAuth + PKCE**](oauth-pkce-zero-to-hero.md), and [**Security Flows**](security-identity-flows.md).
2. **Applied AI Track:** Start with [**RAG**](rag-zero-to-hero.md) and [**Knowledge Graphs**](knowledge-graph.md) → progress to [**Agentic AI**](AgenticAI.md), [**Agentic RAG**](agentic-rag-zero-to-hero.md), and [**MCP**](MCP-zero-to-hero.md) → continue with [**Context Engineering**](context-engineering-zero-to-hero.md), [**Harness Engineering**](harness-engineering-zero-to-hero.md), [**Loop Engineering**](loop-engineering-zero-to-hero.md), and [**AI-Native SDLC**](ai-native-sdlc-zero-to-hero.md) → apply the ideas with the four-part [**Agent Skills & React Harness series**](part_1_agent_skills_instructions_progressive_disclosure.md).