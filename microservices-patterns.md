# Microservices Design Patterns — A Visual Trade-Off Guide

> **19 proven patterns** — visualized, from beginner to interview-ready. Microservices split an app into small, independently deployable services, each owning a business capability. These 19 patterns are the proven answers to routing, discovery, failure, consistency, and safe evolution.

| Patterns | Visual Diagrams | Categories | Real-World Cases |
| :---: | :---: | :---: | :---: |
| **19** | **13** | **5** | **10+ (Netflix, Amazon, Uber, Spotify, LinkedIn)** |

## 01. Why Microservices?

Microservices trade the simplicity of one process for independent deploys, independent scaling, fault isolation, and tech freedom.

```mermaid
flowchart TB
    subgraph Mono["MONOLITH (deploy all-or-nothing · scale whole app)"]
        MUI["UI Layer"] --> MLOG["Users · Orders · Cart · Payment (1 process)"] --> MDB[("One Shared DB")]
    end

    subgraph Micro["MICROSERVICES (deploy, scale & fail independently)"]
        U["Users"] --- UDB[("DB")]
        O["Orders"] --- ODB[("DB")]
        C["Cart"] --- CDB[("DB")]
        P["Payment"] --- PDB[("DB")]
        U --> O
        C --> P
    end
```

## 02. Client Communication (Patterns 01–02)

- **01 · API Gateway:** Single entry point handling routing, response aggregation, auth, rate limiting, logging, and caching (e.g., Netflix Zuul).
- **02 · Backends for Frontends (BFF):** One specialized gateway per client type (Web BFF, Mobile BFF, Desktop BFF) returning tailored payloads (e.g., Netflix, Spotify).

```mermaid
flowchart LR
    subgraph GW["API Gateway (1 gateway for all)"]
        M1["Mobile"] --> G["Gateway<br/>auth · route · aggregate"]
        W1["Web"] --> G
        T1["TV"] --> G
        G --> S1["User · Auth · Cart · Payment"]
    end

    subgraph BFF["Backends for Frontends (tailored per client)"]
        W2["Web"] --> BW["Web BFF"] --> S2["User · Auth · Cart · Payment"]
        M2["Mobile"] --> BM["Mobile BFF"] --> S2
        D2["Desktop"] --> BD["Desktop BFF"] --> S2
    end
```

## 03. Discovery & Resilience (Patterns 03–06)

### 03 · Service Discovery (Service Registry)
Instances register live addresses on startup (Eureka, Consul, Kubernetes etcd); clients or load balancers query the registry to route to healthy instances.

```mermaid
flowchart LR
    U1["UserSvc #1"] -- "1. register" --> REG["Service Registry<br/>UserSvc -> 10.0.0.4, 10.0.0.7"]
    U2["UserSvc #2"] -- "1. register" --> REG
    CL["Client / Gateway"] -- "2. lookup UserSvc" --> REG
    REG -. "3. live addresses" .-> CL
    CL -- "4. call healthy instance" --> U1
```

### 04 · Circuit Breaker
Stops failing dependencies from cascading (Netflix Hystrix → Resilience4j / Polly).

```mermaid
stateDiagram-v2
    [*] --> CLOSED
    CLOSED --> OPEN : failures > threshold (fail fast)
    OPEN --> HALF_OPEN : cooldown expires
    HALF_OPEN --> CLOSED : test request succeeds
    HALF_OPEN --> OPEN : test request fails
```

### 05 · Bulkhead Pattern
Isolates thread/connection pools per dependency so one hanging service exhausts only its own pool, leaving other workloads healthy.

```mermaid
flowchart LR
    W1["Workload 1 (Pool A — full)"] -. "blocked" .-> SA["Service A (DOWN)"]
    W2["Workload 2 (Pool B — healthy)"] --> SB["Service B ✓"]
    W2 --> SC["Service C ✓"]
```

### 06 · Retry Pattern (Exponential Backoff + Jitter)
Re-attempts transient failures with growing delays + random jitter; cap attempts, pair with a circuit breaker, and only retry **idempotent** operations.

```mermaid
flowchart LR
    T1["Try 1 ✗"] -- "+200ms + jitter" --> T2["Try 2 ✗"] -- "+400ms + jitter" --> T3["Try 3 ✗"] -- "+800ms + jitter" --> T4["Try 4 ✓"]
```

## 04. Data Management (Patterns 07–12)

### 07 · Saga Pattern (Distributed Transactions)
Sequences local transactions across services; if a step fails, runs **compensating transactions** backward (Orchestration = central coordinator; Choreography = event-driven).

```mermaid
flowchart LR
    subgraph Forward["1. Forward Local Transactions"]
        B["Booking: create"] --> P["Payment: charge"] --> S["Seat: reserve ✗ (no seats)"] -. "skipped" .-> N["Notify"]
    end
    subgraph Comp["2. Compensating Transactions (backward)"]
        CS["Seat: release"] --> CP["Payment: refund"] --> CB["Booking: cancel"]
    end
    S -. "triggers rollback" .-> CS
```

### 08 · Event Sourcing
Store the append-only log of state-changing events as the source of truth; rebuild state by replaying events (with periodic snapshots).

```mermaid
flowchart LR
    SA["Service A<br/>writes events"] --> ES["Event Store (append-only):<br/>OrderCreated -> ItemAdded -> Paid -> Shipped"]
    ES --> R1["Service A: replay -> state (with snapshots)"]
    ES --> R2["Service B: consume -> build own view"]
```

### 09 · CQRS (Command Query Responsibility Segregation)
Separate write models (validated, normalized) from read models (denormalized, fast, eventually consistent).

```mermaid
flowchart LR
    CMD["Command"] --> WM["Write Model"] --> PDB[("Primary DB")]
    PDB -. "events sync" .-> RDB[("Read DB / Elasticsearch")]
    RDB --> RM["Read Model"] --> QRY["Query"]
```

### 10 · Database per Service
Each service owns its own datastore; other services access its data **only through APIs**, never direct table queries.

```mermaid
flowchart LR
    OS["Order Svc"] --- ODB[("Orders DB (SQL)")]
    US["User Svc"] --- UDB[("Users DB (Doc)")]
    CS["Catalog Svc"] --- CDB[("Catalog DB (Search)")]
    OS -- "API call" --> US -- "API call" --> CS
```

### 11 · Data Sharding
Split large/hot databases across nodes by key (`hash(userId) % N`, range, or geo).

```mermaid
flowchart LR
    R["Router<br/>hash(userId) % 3"] --> S0["Shard 0 (A-H)"]
    R --> S1["Shard 1 (I-P)"]
    R --> S2["Shard 2 (Q-Z)"]
```

### 12 · Polyglot Persistence
Pick the right store per service: Document DB (catalog), Relational DB (orders/ACID), Redis (sessions/hot cache), Elasticsearch (search/analytics).

## 05. Communication & Cross-Cutting (Patterns 13–16)

### 13 · Sidecar Pattern
Helper container in the same pod (e.g., Istio/Envoy, Netflix Prana) handling mTLS, routing, logging, and metrics without touching app code.

```mermaid
flowchart LR
    subgraph Pod["Pod (shared network + volume)"]
        APP["Main App<br/>(business logic only)"] <--> SC["Sidecar (Envoy)<br/>proxy · logs · metrics · mTLS"]
    end
    SC --> EXT["Other Services"]
    SC --> LOG["Log / Metrics Sink"]
```

### 14 · Smart Endpoints, Dumb Pipes
Put business logic inside services; keep transport channels simple (plain HTTP, gRPC, basic event broker) — avoid heavy ESBs.

### 15 · Asynchronous Messaging (Event-Driven)
Publish events and move on; independent subscribers consume at their own pace (Kafka, RabbitMQ, SNS/SQS).

```mermaid
flowchart LR
    O["Order Svc<br/>publish & move on"] --> B["Broker / Topic: 'OrderPlaced'"]
    B --> I["Inventory Svc"]
    B --> N["Notification Svc"]
    B --> A["Analytics Svc"]
```

### 16 · Consumer-Driven Contracts (CDC)
Consumers declare expected API contracts (e.g., Pact); providers run contract tests in CI to catch breaking changes before deployment.

## 06. Deployment & Evolution (Patterns 17–19)

### 17 · Strangler Fig Pattern
Migrate a monolith incrementally behind a facade/proxy, routing migrated features to new services until the monolith is retired.

```mermaid
flowchart LR
    C["Clients"] --> F["Facade / Proxy"]
    F -- "not-yet-migrated" --> M["Monolith (shrinking)"]
    F -- "migrated" --> S1["Catalog Svc ✓"]
    F -- "migrated" --> S2["Checkout Svc ✓"]
```

### 18 · Shadow Deployment (Traffic Mirroring)
Mirror live traffic to v2 alongside v1; v1 serves users while v2 outputs are logged and compared with zero user impact.

```mermaid
flowchart LR
    U["User"] --> LB["LB / Proxy"]
    LB -- "live" --> V1["v1 (live)<br/>serves user"]
    LB -. "mirrored copy" .-> V2["v2 (shadow)<br/>logged only"] --> CMP["Compare & Monitor<br/>errors · latency · output"]
```

### 19 · Stateless Services
Keep no client state in instance memory; store state in tokens (JWT) or external stores (DB/Redis) so any instance handles any request.

```mermaid
flowchart LR
    R["Requests + token"] --> LB["Load Balancer"]
    LB --> I1["Instance 1"] --> ST[("External Store<br/>DB / Redis")]
    LB --> I2["Instance 2"] --> ST
    LB --> I3["Instance 3"] --> ST
```

## 07. Pattern Cheat Sheet

| Pattern | Problem It Solves | Reach For It When… |
| :--- | :--- | :--- |
| **API Gateway** | Clients juggling many services | You want one entry point + central auth/routing |
| **BFF** | One-size-fits-all APIs | Web/mobile/desktop need tailored responses |
| **Service Discovery** | Instances move & scale | Dynamic environments (K8s, autoscaling) |
| **Circuit Breaker** | Cascading failures | A dependency may be slow/down |
| **Bulkhead** | Shared-resource exhaustion | Isolate critical from non-critical calls |
| **Retry** | Transient failures | Idempotent calls over flaky networks |
| **Saga** | Distributed transactions | One action spans multiple services' data |
| **Event Sourcing** | Losing history / audit | You need full audit trail & replay |
| **CQRS** | Read/write mismatch | Reads vastly outnumber writes |
| **Database per Service** | Data coupling | Always — the microservices default |
| **Data Sharding** | DB too big / hot | Data outgrows a single node |
| **Polyglot Persistence** | Wrong DB for the job | Different services need different stores |
| **Sidecar** | Cross-cutting plumbing | Logging/mesh/proxy without app changes |
| **Smart Endpoints, Dumb Pipes** | Heavy middleware | Keep logic in services, pipes simple |
| **Async Messaging** | Tight coupling & spikes | Fire-and-forget, fan-out, buffering |
| **Consumer-Driven Contracts** | Breaking callers on change | Frequent independent deploys |
| **Strangler Fig** | Risky monolith rewrite | Migrate legacy incrementally |
| **Shadow Deployment** | Risky releases | Test new version on real traffic safely |
| **Stateless Services** | Hard scaling/recovery | Almost always — a scaling default |
