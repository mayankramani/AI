# High-Throughput, Low-Latency E-Commerce System Architecture

This document outlines the distributed system architecture for a highly scalable, low-latency e-commerce platform capable of handling massive read/write traffic and sudden flash-sale spikes.

## 1. High-Level Architecture Diagram

```mermaid
flowchart TB
    %% Styling
    classDef client fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000
    classDef edge fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#000
    classDef service fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px,color:#000
    classDef cache fill:#ffebee,stroke:#b71c1c,stroke-width:2px,color:#000
    classDef queue fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,color:#000
    classDef db fill:#e8eaf6,stroke:#1a237e,stroke-width:2px,color:#000
    classDef external fill:#eceff1,stroke:#37474f,stroke-width:2px,stroke-dasharray: 5 5,color:#000

    %% Clients
    subgraph Clients["Client Layer"]
        Web["Web App (SPA / SSR)"]:::client
        Mobile["Mobile Apps (iOS / Android)"]:::client
    end

    %% Edge Layer
    subgraph Edge["Edge & Ingress Layer"]
        DNS["Geo-DNS (Route53)"]:::edge
        CDN["CDN (CloudFront / Cloudflare)<br/>Static Assets & Edge Caching"]:::edge
        WAF["WAF & DDoS Protection"]:::edge
        GLB["Global Load Balancer (L7)"]:::edge
        APIGW["API Gateway<br/>Auth, Rate Limiting, Routing"]:::edge
    end

    %% Core Microservices
    subgraph Services["Core Microservices (Auto-Scaling K8s Pods)"]
        UserSvc["User & Auth Service"]:::service
        CatalogSvc["Product Catalog Service"]:::service
        SearchSvc["Search & Recommendation Service"]:::service
        CartSvc["Shopping Cart Service"]:::service
        InventorySvc["Inventory Service"]:::service
        OrderSvc["Order & Checkout Service"]:::service
        PaymentSvc["Payment Service"]:::service
        NotifSvc["Notification Service"]:::service
    end

    %% Caching Layer
    subgraph Cache["Distributed Caching Layer"]
        RedisCatalog["Redis Cluster<br/>(Product & Session Cache)"]:::cache
        RedisCart["Redis Cluster<br/>(Cart State & Inventory Locks)"]:::cache
    end

    %% Event Bus
    subgraph Messaging["Event Streaming & Async Messaging"]
        Kafka["Apache Kafka<br/>(Order, Payment, Inventory Events)"]:::queue
    end

    %% Data Storage Layer
    subgraph Data["Polyglot Persistence Layer"]
        UserDB[("User DB<br/>(PostgreSQL)")]:::db
        CatalogDB[("Catalog DB<br/>(DynamoDB / MongoDB)")]:::db
        SearchIdx[("Search Engine<br/>(Elasticsearch / OpenSearch)")]:::db
        InventoryDB[("Inventory DB<br/>(Sharded PostgreSQL)")]:::db
        OrderDB[("Order & Ledger DB<br/>(Sharded PostgreSQL / Spanner)")]:::db
        ObjectStore[("Object Storage<br/>(S3 - Product Media)")]:::db
    end

    %% External Systems
    subgraph External["Third-Party Integrations"]
        PSP["Payment Gateways<br/>(Stripe / Adyen)"]:::external
        Comms["Email / SMS / Push<br/>(SES / Twilio / FCM)"]:::external
    end

    %% Connections - Client to Edge
    Web & Mobile --> DNS
    DNS --> CDN
    CDN --> ObjectStore
    CDN --> WAF
    WAF --> GLB
    GLB --> APIGW

    %% Connections - API Gateway to Services
    APIGW --> UserSvc
    APIGW --> CatalogSvc
    APIGW --> SearchSvc
    APIGW --> CartSvc
    APIGW --> OrderSvc

    %% Connections - Service to Cache & DB
    UserSvc --> RedisCatalog
    UserSvc --> UserDB

    CatalogSvc --> RedisCatalog
    CatalogSvc --> CatalogDB

    SearchSvc --> SearchIdx

    CartSvc --> RedisCart

    OrderSvc --> InventorySvc
    OrderSvc --> PaymentSvc
    OrderSvc --> OrderDB

    InventorySvc --> RedisCart
    InventorySvc --> InventoryDB

    PaymentSvc --> PSP
    PaymentSvc --> OrderDB

    %% Connections - Async Event-Driven Flows
    CatalogDB -.->|CDC / Debezium| Kafka
    Kafka -.->|Index Updates| SearchSvc
    OrderSvc -->|OrderCreated| Kafka
    PaymentSvc -->|PaymentSucceeded / Failed| Kafka
    InventorySvc -->|StockReserved / Released| Kafka
    Kafka --> NotifSvc
    NotifSvc --> Comms
```

## 2. Component Breakdown & Design Decisions

| Layer | Component | Primary Responsibility | Scalability & Low-Latency Strategy |
| :--- | :--- | :--- | :--- |
| **Edge** | **CDN & WAF** | Serve product images, JS/CSS, and block malicious traffic. | Caches static and semi-static catalog pages at edge PoPs close to users, cutting latency to $< 50\text{ ms}$. |
| **Ingress** | **API Gateway** | Request routing, JWT validation, and rate limiting. | Token bucket rate limiting protects downstream services during flash sales. |
| **Catalog & Search** | **Catalog & Search Services** | Product browsing, filtering, and full-text search. | Read-heavy ($99:1$ read/write ratio). Backed by **Redis** for hot items and **Elasticsearch** synced via Change Data Capture (CDC). |
| **Cart** | **Shopping Cart Service** | High-frequency add/remove/update cart operations. | Stored in **Redis Cluster** with persistence (AOF/RDB) for sub-millisecond reads/writes and automatic TTL expiration for guest carts. |
| **Inventory** | **Inventory Service** | Real-time stock tracking and reservation. | Uses **Redis Lua scripts** for atomic stock reservation during flash sales, asynchronously synced to **Sharded PostgreSQL**. |
| **Checkout** | **Order & Payment Services** | Orchestrates checkout, order creation, and payments. | Implements the **Saga Pattern** (via Kafka) for distributed transactions and **Idempotency Keys** to prevent duplicate charges. |
| **Messaging** | **Apache Kafka** | Decouples synchronous checkout from async workflows. | Absorbs traffic spikes and ensures reliable delivery for notifications, analytics, and inventory reconciliation. |

## 3. Polyglot Persistence & Data Synchronization

### Database Selection by Domain

| Domain | Primary Database | Acceleration Layer | Consistency Model | Why This Choice? |
| :--- | :--- | :--- | :--- | :--- |
| **Product Catalog** | Document DB (MongoDB / DynamoDB) | Redis + CDN | Eventual | Handles polymorphic schemas (e.g., laptop specs vs. shirt sizes) without joins; scales horizontally for $99:1$ read workloads. |
| **Inventory** | Relational DB (Sharded PostgreSQL) | Redis (Atomic Lua) | Strong (ACID) | Prevents overselling via row-level locks / optimistic concurrency; Redis absorbs flash-sale hot-key contention. |
| **Pricing** | Relational DB (PostgreSQL) | Redis (Short TTL) | Strong (write) / Bounded staleness (read) | Enforces exact `DECIMAL` math, promo rules, and audit trails; decoupled from Catalog so price updates don't bust catalog caches. |
| **Search** | Search Engine (Elasticsearch / OpenSearch) | Query Cache | Eventual (CDC) | Inverted indexes power sub-50ms full-text search, typo tolerance, relevance ranking, and faceted filtering. |

### Cross-Database Integrity & Progressive Consistency

* **Logical Foreign Keys:** Services never use cross-database SQL `FOREIGN KEY` constraints. Instead, they share an immutable `sku_id` and maintain integrity via event-driven sync (`SKUCreated`, `SKUArchived` via the Transactional Outbox Pattern) and soft deletes.
* **Progressive Consistency:**
  1. **Search Results (Eventual):** Syncs only state transitions (`in_stock: true/false`), not every decrement. Out-of-stock items are demoted in ranking rather than deleted.
  2. **Product Detail Page (Near-Real-Time):** BFF fetches static details from Catalog and performs a live stock check against the Inventory Service.
  3. **Checkout (Strong):** Atomic reservation acts as the final gatekeeper so two users can never buy the last unit.

## 4. Checkout & Cart Inventory Reservation Flow

### Core Design Principle: Never Lock on "Add to Cart"

Locking inventory when a user clicks **Add to Cart** creates a massive vulnerability: bots or indecisive shoppers can add all units to their carts and lock out real buyers (inventory hoarding / Denial of Inventory).

Instead, the system uses a **Two-Phase TTL Reservation**:

1. **Add to Cart (Optimistic / No Lock):** Simply stores `{sku_id, qty}` in the user's Redis Cart. Stock is *not* decremented.
2. **Enter Checkout (Soft Reservation with TTL):** When the user clicks **Proceed to Checkout**, the Inventory Service atomically moves units from `available_qty` to `reserved_qty` with a strict **TTL (e.g., 10–15 minutes)**.
3. **Commit or Auto-Release:**
   * **Payment Succeeds:** Reservation is finalized (`reserved_qty` is permanently deducted, Order is `CONFIRMED`).
   * **Payment Fails or TTL Expires:** A background reconciliation worker (or delayed queue event) automatically releases `reserved_qty` back to `available_qty` and marks the order `CANCELLED`.

### Checkout & Reservation Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CartSvc as Cart Service (Redis)
    participant OrderSvc as Order / Checkout Service
    participant InvSvc as Inventory Service (Redis + PG)
    participant PaySvc as Payment Service (PSP)
    participant Kafka as Kafka / Delay Queue

    %% Phase 1: Add to Cart (No Lock)
    Note over User, CartSvc: Phase 1: Add to Cart (No Inventory Lock)
    User->>CartSvc: Add SKU-123 (qty: 1)
    CartSvc-->>User: 200 OK (Saved in Cart)

    %% Phase 2: Initiate Checkout (TTL Soft Lock)
    Note over User, Kafka: Phase 2: Initiate Checkout (10-Min TTL Reservation)
    User->>OrderSvc: POST /checkout (Idempotency-Key)
    OrderSvc->>InvSvc: ReserveStock(SKU-123, qty: 1, TTL: 10m)
    
    alt Stock Available
        InvSvc->>InvSvc: Atomic Lua DECR available / INCR reserved<br/>Persist reservation (expires_at = NOW + 10m)
        InvSvc-->>OrderSvc: 200 OK (ReservationID)
        OrderSvc->>OrderSvc: Create Order (Status: PENDING_PAYMENT)
        OrderSvc->>Kafka: Schedule Expiration Check (Delay: 10m)
        OrderSvc-->>User: 200 OK (Proceed to Payment UI)
    else Out of Stock
        InvSvc-->>OrderSvc: 409 Conflict (Insufficient Stock)
        OrderSvc-->>User: 409 Conflict ("Item just sold out")
    end

    %% Phase 3: Payment Execution
    Note over User, Kafka: Phase 3: Payment & Finalization
    User->>PaySvc: Submit Payment (OrderID, Idempotency-Key)
    PaySvc->>PaySvc: Charge Card via Stripe/Adyen

    alt Payment Succeeded
        PaySvc->>Kafka: Publish PaymentSucceeded(OrderID)
        Kafka->>OrderSvc: Consume PaymentSucceeded -> Status: CONFIRMED
        Kafka->>InvSvc: Consume PaymentSucceeded -> Commit Reservation
        Kafka->>CartSvc: Clear User Cart
    else Payment Failed
        PaySvc->>Kafka: Publish PaymentFailed(OrderID)
        Kafka->>OrderSvc: Consume PaymentFailed -> Status: FAILED
        Kafka->>InvSvc: Consume PaymentFailed -> Release Reserved Stock
    else User Abandons (TTL Expires after 10m)
        Kafka->>OrderSvc: Trigger Expiration Check(OrderID)
        OrderSvc->>OrderSvc: If still PENDING_PAYMENT -> Status: EXPIRED
        OrderSvc->>InvSvc: Release Reserved Stock (available_qty += 1)
    end
```

### Handling Edge Cases

* **Late Payment After TTL Expiry:** If a user's payment succeeds after the reservation already expired, the Order Service checks if stock is still available to re-reserve. If the item sold out, the Payment Service automatically triggers a **compensating refund** and notifies the user.
* **Duplicate Clicks / Network Retries:** Every checkout and payment request requires a client-generated **Idempotency Key** (`UUID`) stored in Redis/PostgreSQL so retries return the original response instead of double-reserving stock or double-charging the card.

## 5. Capacity Estimation (Back-of-the-Envelope Math)

### Baseline Assumptions

* **Daily Active Users (DAU):** $50\text{ million}$
* **Read-to-Write Ratio:** $100:1$
* **Daily Orders:** $5\text{ million}$ orders/day (avg. 2 items per order)
* **Peak Multipliers:** $5\times$ normal peak, $20\times$ flash-sale peak
* **Total Active SKUs:** $50\text{ million}$

### Traffic Estimation (QPS & TPS)

* **Order / Checkout Writes:**
  * **Average:** $\frac{5,000,000}{86,400} \approx 58\text{ TPS}$
  * **Normal Peak ($5\times$):** $\approx 300\text{ TPS}$
  * **Flash Sale Peak ($20\times$):** $\approx 1,200\text{ TPS}$ (concentrated on hot SKUs, requiring Redis atomic `DECR`)
* **Catalog & Search Reads ($500\text{M}$ reqs/day):**
  * **Average:** $\approx 5,800\text{ QPS}$
  * **Normal Peak ($5\times$):** $\approx 30,000\text{ QPS}$
  * **Flash Sale Peak ($20\times$):** $\approx 115,000\text{ QPS}$

### Storage Estimation (5-Year Horizon)

| Domain | Avg. Record Size | Volume | 5-Year Storage |
| :--- | :--- | :--- | :--- |
| **Product Catalog (MongoDB)** | $10\text{ KB}$ | $50\text{M}$ SKUs | $\mathbf{500\text{ GB}}$ |
| **Product Media (S3/CDN)** | $500\text{ KB}$ (5 images) | $50\text{M}$ SKUs | $\mathbf{25\text{ TB}}$ |
| **Inventory (PostgreSQL)** | $200\text{ Bytes}$ | $50\text{M}$ SKUs | $\mathbf{10\text{ GB}}$ |
| **Orders (PostgreSQL)** | $2\text{ KB}$ | $9.1\text{B}$ orders | $\mathbf{18.2\text{ TB}}$ |

* **Architectural Takeaway:** Inventory is small ($10\text{ GB}$) and only needs sharding/Redis for **write contention**, whereas Orders ($18.2\text{ TB}$) require **sharding** and **cold-storage archiving**.

### Cache Sizing (Redis) & Bandwidth

* **Hot Catalog (80/20 Rule):** $20\% \times 500\text{ GB} = 100\text{ GB}$
* **Inventory & Pricing:** $10\text{ GB} + 10\text{ GB} = 20\text{ GB}$
* **Total Provisioned Redis Cluster:** $\approx 350\text{--}400\text{ GB}$ (accounting for $2\times$ replication and ~30% overhead).
* **Peak Bandwidth:** $2.4\text{ Gbps}$ for catalog API responses; $120\text{ Gbps}$ for media (fully offloaded to CDN).

## 6. High-Level Data Partitioning & Sharding Strategy

### Sharding Keys by Domain

| Domain | Engine | Shard Key | Strategy | Why This Key? |
| :--- | :--- | :--- | :--- | :--- |
| **Product Catalog** | MongoDB | `product_id` | Hashed sharding | Prevents range hot spots; enables single-shard lookups for Product Detail Pages. |
| **Inventory** | PostgreSQL (Citus/Vitess) | `sku_id` | Consistent Hashing | Isolates stock locks per SKU and supports horizontal write scaling. |
| **Orders** | PostgreSQL | `user_id` | Hash sharding | Keeps a user's entire order history on a single shard (avoids scatter-gather queries). |
| **Search** | Elasticsearch | `product_id` | Default hash routing | Evenly distributes documents and inverted index segments across nodes. |

### High-Level Scaling Trade-Offs

* **Single-Shard `order_id` Lookups:** Because `OrderDB` is sharded by `user_id`, looking up an order by `order_id` alone would normally require querying every shard. To avoid this, embed the `shard_id` (derived from `user_id`) directly into the 64-bit **Snowflake ID** of `order_id`, allowing both user-history and direct-order queries to route to a single shard.
* **Flash-Sale Hot Shards (Inventory Bucketing):** For viral flash-sale SKUs, sharding by `sku_id` still concentrates all writes on one shard/Redis key. Mitigate this by splitting a hot SKU's stock across $N$ logical buckets (e.g., `SKU_991#0` to `SKU_991#9`) and routing checkout requests randomly across buckets, multiplying write throughput by $N\times$.
* **Time-Based Partitioning & Archiving:** To manage the $18.2\text{ TB}$ 5-year order volume, each `OrderDB` shard uses monthly time-based partitions. Partitions older than 12 months are detached and archived to cold object storage (S3), keeping active indexes small enough to stay in RAM.

## 7. High-Level Failure Modes & Resilience

### 1. Failure Isolation & Graceful Degradation

* **Circuit Breakers & Bulkheads:** Isolate non-critical features (e.g., Personalized Recommendations, Reviews, Wishlist) from the critical path (Catalog, Cart, Checkout). If the Recommendation Service degrades, its circuit breaker opens and the Product Page falls back to cached "Top Sellers" without impacting checkout.
* **Priority Load Shedding:** During extreme flash-sale spikes, the API Gateway prioritizes **Checkout & Payment** traffic over non-essential read traffic (e.g., order history, analytics, or heavy faceted search) to protect revenue-generating flows.

### 2. Async Resilience & Dead Letter Queues (DLQs)

* **Retries with Exponential Backoff & Jitter:** Transient downstream failures (e.g., Payment Gateway timeouts or temporary DB blips) are retried with jitter to prevent retry storms.
* **Dead Letter Queues (DLQs):** Poison-pill Kafka messages (e.g., malformed payloads or unrecoverable processing errors) are routed to a DLQ after max retries so they do not block partition consumption. Engineers receive alerts and can replay messages once fixed.

### 3. Cache & Database Fault Tolerance

* **Cache Stampede Protection:** If a hot flash-sale SKU expires in Redis, thousands of concurrent requests could hit MongoDB/PostgreSQL simultaneously. Prevent this using **request coalescing (singleflight)** or probabilistic early cache refresh.
* **Multi-AZ High Availability:** `InventoryDB` and `OrderDB` run with synchronous Multi-AZ replication ($\text{RPO} = 0$) and automated failover so an Availability Zone outage does not lose committed orders or cause overselling.

### 4. Multi-Region Strategy

* **Reads (Active-Active):** Product Catalog, Search, and CDN are deployed Active-Active across multiple regions via Geo-DNS with async cross-region replication, keeping global browse latency under $50\text{ ms}$.
* **Writes (Regional Home-Sharding / Active-Passive):** Inventory and Orders are pinned to a primary region (or regional fulfillment warehouses) to preserve strong ACID consistency without paying cross-region consensus latency on every checkout. In a full-region disaster, traffic fails over to a warm standby region.

## 8. Tiered Load Balancing & Service Mesh Strategy

Instead of using a single load balancer for all microservices (high blast radius) or provisioning a separate cloud load balancer per service (high cost and latency), the platform uses a **two-tier load balancing model**:

| Layer | Traffic Direction | Pattern Used | Typical Tech | Primary Role |
| :--- | :--- | :--- | :--- | :--- |
| **Edge / External** | Client $\rightarrow$ API Gateway (North-South) | **Shared Edge LB** (Anycast / Multi-AZ) | AWS ALB/NLB, Cloudflare, GCP Cloud LB | TLS termination, WAF, DDoS protection, routing to API Gateway cluster. |
| **Internal / Cluster** | Gateway $\rightarrow$ Services, Service $\rightarrow$ Service (East-West) | **Per-Service Logical LB** (Client-Side / Sidecar) | Envoy (Istio/Linkerd), eBPF (Cilium), gRPC LB | Independent scaling, health checks, circuit breaking, mTLS, zero extra hop. |

* **Why Shared at the Edge:** Centralizes public IPs, TLS certificates, WAF rules, and global rate limiting without exposing internal services.
* **Why Per-Service Internally:** Prevents noisy-neighbor saturation (e.g., a 115,000 QPS Catalog spike cannot starve Checkout traffic) and allows custom routing policies per service (e.g., *Least Connections* for Checkout vs. *Round Robin* for Catalog).
* **Dedicated Internal Cloud LBs (Exception):** Provisioned only for cross-VPC/cross-cluster boundaries, such as routing into an isolated PCI-DSS Payment cluster.

## 9. Staff-Level Architectural Trade-Offs

A Staff-level design is defined not just by the components chosen, but by explicitly articulating **what was sacrificed** and **when a different approach is better**.

| Decision Area | Chosen Approach | What We Gain | What We Sacrifice (Trade-Off) | When to Choose the Alternative |
| :--- | :--- | :--- | :--- | :--- |
| **System Architecture** | **Event-Driven Microservices** | Independent scaling ($100:1$ read/write skew), polyglot persistence, fault isolation, and autonomous team deployments. | Distributed tracing complexity, network latency, eventual consistency, and operational overhead. | Use a **Modular Monolith** for early-stage startups with small teams and low traffic; extract services only when scaling or org bottlenecks appear. |
| **Consistency Model** | **Progressive Consistency** (Eventual $\rightarrow$ Strong) | Sub-50ms search/browse latency while guaranteeing zero overselling at checkout. | Brief staleness window (100ms–2s) where a user may click an item in Search only to see "Out of Stock" on the Product Page. | Use **Strong Consistency everywhere** only for ultra-low-volume, high-value luxury/auction goods where any stale UI is unacceptable. |
| **Inventory Locking** | **Checkout TTL Reservation** (No lock on Add-to-Cart) | Eliminates cart-hoarding attacks and bot Denial-of-Inventory; maximizes conversion rate. | A user can add an item to their cart and lose it before clicking Checkout during a flash sale. | Use **Strict Early Locking** (with very short TTLs, e.g., 5 mins) for concert/airline ticketing where seat selection is unique. |
| **Data Storage** | **Polyglot Persistence** (MongoDB + PG + ES + Redis) | Optimal engine per access pattern (flexible catalog, ACID inventory, inverted-index search). | No cross-domain SQL joins or foreign keys; requires CDC pipelines, Outbox Pattern, and multi-DB ops expertise. | Use a **Single Relational DB (PostgreSQL)** with JSONB and full-text search for small-to-medium workloads ($< 1,000\text{ QPS}$). |
| **Workflow Execution** | **Async Sagas via Kafka** | Fast checkout responses, traffic spike absorption, and decoupled downstream services (notifications, analytics). | Harder debugging, out-of-order event handling, and the need to build idempotent consumers and compensating refunds. | Use **Synchronous 2PC / Monolithic Transactions** when workflows are simple, low-throughput, and reside within a single database. |

## 10. Observability, SLIs/SLOs & Alerting

### Critical User Journeys: SLIs, SLOs & Error Budgets

Telemetry is anchored to user experience and revenue, measuring **tail latency (p99)** rather than averages:

| User Journey | Availability SLO | Latency SLO (p99) | Domain / Business SLI | 30-Day Error Budget |
| :--- | :--- | :--- | :--- | :--- |
| **Search & Browse** | 99.9% | $< 150\text{ ms}$ | CDC Inventory-to-Search lag $< 2\text{ s}$ | ~43.2 min |
| **Product Detail Page (PDP)** | 99.95% | $< 200\text{ ms}$ | Cache hit ratio $> 95\%$ | ~21.6 min |
| **Cart & Stock Reservation** | 99.99% | $< 250\text{ ms}$ | Oversell rate $= 0\%$ | ~4.3 min |
| **Checkout & Payment** | 99.99% | $< 800\text{ ms}$ | Payment webhook reconciliation lag $< 30\text{ s}$ | ~4.3 min |

* **Error Budget Policy:** Exhausting a service's monthly error budget freezes non-critical feature releases until reliability and root-cause fixes are deployed.

### The Three Pillars at High Throughput

* **Metrics (Prometheus / Mimir + Grafana):** Track **RED** (Rate, Errors, Duration) at the API Gateway and Service Mesh, plus **USE** (Utilization, Saturation, Errors) on stateful bottlenecks—Redis evictions, PostgreSQL connection pool/lock wait times, and Kafka consumer lag.
* **Distributed Tracing (OpenTelemetry + Jaeger/Tempo):** Propagate W3C `traceparent` headers and business `correlation_id` (`order_id`) across HTTP/gRPC **and** Kafka/RabbitMQ message headers to stitch async checkout, shipment, and notification flows into a single end-to-end waterfall trace. Use **tail-based sampling** (100% of errors and requests $> 500\text{ ms}$; 0.5%–1% of healthy traffic) to control storage costs at 115,000 QPS.
* **Structured Logging (OpenSearch / Loki):** Emit JSON logs stamped with `trace_id`, `user_id`, `sku_id`, and `order_id`. Scrub PII (cards, emails, tokens) at the collector edge before indexing.

### Symptom-Based & Business Alerting

* **Multi-Window SLO Burn-Rate Alerts:** Page on-call only when error budget burn threatens the SLO (e.g., burning 2% of the 30-day budget in 1 hour), avoiding noisy CPU-threshold alerts during healthy flash-sale autoscaling.
* **Business Anomaly Detection:** Alert on sudden drops in **Orders/Minute**, spikes in **Payment Gateway Decline Rates** (triggering PSP failover), and rising **Kafka DLQ** depth.

## 11. Security, Compliance & Attack Mitigation

Security is implemented using **Defense-in-Depth**—multiple independent layers so that if one control is bypassed, the next layer stops the attack.

### 1. How to Stop Common Application Attacks (Threat & Mitigation Matrix)

| Attack Vector | Target Layer | How We Stop It |
| :--- | :--- | :--- |
| **DDoS (L3/L4 Volumetric & L7 HTTP Floods)** | Edge / CDN | **Anycast scrubbing & CDN absorption** (Cloudflare / AWS Shield Advanced) absorb volumetric floods at the edge; **WAF rate-based rules** block L7 HTTP floods before they reach origin servers. |
| **Flash-Sale Scalper Bots & Inventory Hoarding** | Edge / API Gateway | **Bot Management** (JA3/JA4 TLS fingerprinting, behavioral telemetry), **Virtual Waiting Rooms** during drops, **granular rate limiting** (IP + Device + Account + SKU), and **adaptive invisible challenges** (Turnstile / reCAPTCHA v3). |
| **SQL Injection (SQLi) & NoSQL Injection** | Application / DB | **Parameterized queries / prepared statements** everywhere (never string-concatenated SQL), strict schema validation on JSON payloads, and **least-privilege DB roles** (services cannot drop tables or read other schemas). |
| **XSS & CSRF** | Web Client / API | Strict **Content Security Policy (CSP)** headers, output encoding, **`HttpOnly` + `Secure` + `SameSite=Strict/Lax` cookies**, and anti-CSRF tokens for state-changing requests. |
| **Credential Stuffing & Account Takeover (ATO)** | Auth / API Gateway | **Adaptive MFA**, leaked-password checks, **Argon2id / bcrypt** password hashing, and **sliding-window rate limiting** on `/login` and `/reset-password` endpoints. |
| **Price / Cart Tampering (Business Logic Abuse)** | Order & Pricing Services | **Never trust client-supplied prices or discounts.** The Order Service always re-fetches authoritative prices and validates coupon eligibility server-side from the Pricing Service before charging. |
| **BOLA / IDOR (Accessing Other Users' Orders)** | Microservices | Enforce **object-level authorization** on every request (e.g., verify `order.user_id == jwt.sub` before returning order details) and use non-sequential IDs (UUIDs / Snowflake IDs). |

### 2. Payment Security & PCI-DSS Compliance

* **Zero Card-Data Footprint (Tokenization):** Raw credit card numbers (PAN) and CVVs **never** touch our API Gateway or backend servers. The frontend uses PSP-hosted fields (**Stripe Elements / Adyen Drop-in**) to send card data directly to the Payment Gateway and receives a single-use **payment token**, drastically reducing PCI-DSS audit scope (SAQ-A).
* **Webhook Verification:** Every incoming payment confirmation webhook from Stripe/Adyen is verified using **HMAC-SHA256 cryptographic signatures** and timestamp checks to prevent spoofed "PaymentSucceeded" attacks.

### 3. Zero-Trust Internal Network & Data Protection

* **Encryption in Transit (TLS 1.3 & mTLS):** All external traffic enforces **TLS 1.3** with HSTS. Inside the Kubernetes cluster, the **Service Mesh (Envoy/Istio)** enforces **mutual TLS (mTLS)** with short-lived SPIFFE certificates so a compromised pod cannot sniff traffic or impersonate another service.
* **Encryption at Rest & Key Management:** All databases, Kafka brokers, and S3 buckets use **AES-256 encryption** with **KMS envelope encryption** and automated key rotation. Sensitive PII (emails, addresses, phone numbers) is encrypted at the application/field level and redacted from logs.
* **Secrets & Supply-Chain Security:** API keys and DB credentials are stored in a **Secrets Manager** (HashiCorp Vault / AWS Secrets Manager) with automatic rotation—never hardcoded in Git. CI/CD pipelines enforce container image scanning, SBOM generation, and dependency vulnerability checks.

## 12. Analytics, Funnel Tracking & Event Pipeline

To answer stakeholder questions (e.g., *"How many users added items to their cart vs. actually completed an order?"*) without degrading live checkout performance, analytical queries **never** run against production OLTP databases. Instead, events flow asynchronously into a decoupled **OLAP (Online Analytical Processing) pipeline**.

### Analytics Architecture Diagram

```mermaid
flowchart LR
    classDef client fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000
    classDef service fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px,color:#000
    classDef queue fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,color:#000
    classDef olap fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#000
    classDef bi fill:#eceff1,stroke:#37474f,stroke-width:2px,color:#000

    subgraph Sources["Event Sources"]
        ClientSDK["Web / Mobile SDK<br/>(ProductViewed, Search)"]:::client
        CoreSvcs["Cart & Order Services<br/>(ItemAddedToCart, OrderCompleted)"]:::service
    end

    subgraph Ingestion["Event Ingestion & Bus"]
        Collector["Analytics Collector API<br/>(Schema Registry Validation)"]:::service
        Kafka["Apache Kafka<br/>(Clickstream & Domain Topics)"]:::queue
    end

    subgraph HotPath["Real-Time Path (Seconds Latency)"]
        Flink["Apache Flink<br/>(Dedupe, Enrich, Windowing)"]:::olap
        ClickHouse[("Real-Time OLAP<br/>(ClickHouse / Pinot)")]:::olap
    end

    subgraph ColdPath["Batch Path (Minutes/Hours Latency)"]
        DataLake[("Data Lake<br/>(S3 + Apache Iceberg / Parquet)")]:::olap
        Warehouse[("Data Warehouse<br/>(BigQuery / Snowflake + dbt)")]:::olap
    end

    subgraph Consumption["Stakeholder Consumption"]
        LiveDash["Live Flash-Sale Dashboards<br/>(Grafana / Superset)"]:::bi
        BI["Executive BI & Funnels<br/>(Looker / Tableau)"]:::bi
    end

    ClientSDK -->|Batched HTTP| Collector
    Collector --> Kafka
    CoreSvcs -->|Outbox / CDC| Kafka

    Kafka --> Flink --> ClickHouse --> LiveDash
    Kafka --> DataLake --> Warehouse --> BI
```

### Dual-Source Event Collection

| Event Type | Source | Examples | Why This Source? |
| :--- | :--- | :--- | :--- |
| **Behavioral / Clickstream** | **Client-Side** (Web/Mobile SDK $\rightarrow$ Collector) | `ProductViewed`, `SearchPerformed`, `CartDrawerOpened` | Captures UI interactions that never hit backend databases. |
| **Transactional / Revenue** | **Server-Side** (Microservices $\rightarrow$ Kafka) | `ItemAddedToCart`, `CheckoutInitiated`, `OrderCompleted` | **100% accurate**, immune to ad-blockers (which drop 10–25% of client events), and serves as the financial source of truth. |

### Funnel Metrics & Conversion Math

Every event uses a standardized envelope (`event_id`, `event_type`, `user_id`, `anonymous_id`, `session_id`, `sku_id`, `timestamp`):

$$
\text{Cart-to-Order Conversion Rate} = \frac{\text{Unique Users with } \texttt{OrderCompleted}}{\text{Unique Users with } \texttt{ItemAddedToCart}} \times 100
$$

### Staff-Level Analytics Edge Cases

* **Identity Stitching (Guest $\rightarrow$ Logged-In):** Maps `anonymous_id` to `user_id` upon login via an **Identity Graph** table so a guest who adds to cart and then signs in at checkout is tracked as a single user across the funnel.
* **Exact vs. Approximate Counting:** Live dashboards (ClickHouse/Pinot) use **HyperLogLog (HLL)** sketches for sub-second unique-user counts across 50M DAU; exact `COUNT(DISTINCT)` runs in the Cloud Data Warehouse for financial reporting.
* **Schema Governance & Deduplication:** A **Schema Registry (Protobuf / Avro)** prevents breaking event renames in CI/CD, while `event_id` deduplication in Flink and dbt ensures mobile network retries never double-count orders.

## 13. Self-Healing, Messaging Patterns & 12 AM Flash-Sale Playbook

### 1. Self-Healing Architecture (Detect $\rightarrow$ Isolate $\rightarrow$ Recover)

A self-healing system recovers from failures automatically without manual intervention:

* **Compute Layer (Kubernetes):** **Liveness probes** restart deadlocked containers; **Readiness probes** remove slow/unhealthy pods from load balancers; **HPA & Multi-AZ ReplicaSets** automatically replace failed nodes.
* **Traffic Layer (Service Mesh / App):** **Circuit Breakers** trip to *Open* on downstream failure, serve fallbacks, and auto-recover via *Half-Open* probes; **Bulkheads** isolate thread/DB pools per dependency.
* **Deployment Layer (Progressive Delivery):** Canary controllers (**Argo Rollouts / Flagger**) automatically abort and roll back deployments if 5xx errors or p99 latency breach SLOs.
* **Data/Async Layer:** Failed messages route to **DLQs** and are automatically replayed by reconciliation workers once downstream services recover.

### 2. Notifications Service, RabbitMQ vs. Kafka & Large Payloads (20 MB)

* **Notifications Architecture:** Consumes `OrderConfirmed` events, checks user preferences/templates, fans out to channel-specific queues (`email`, `sms`, `push`), enforces per-provider rate limits, and uses **idempotency keys** (`order_id + event_type`) to prevent duplicate alerts.
* **RabbitMQ vs. Kafka:** Use **RabbitMQ** for task/work queues needing complex routing, per-message ACKs, and built-in retry/TTL semantics (Notifications, Billing). Use **Kafka** for high-throughput event streaming, durable log replay, and multi-consumer fan-out (Analytics, Search CDC, Audit).
* **Handling 20 MB Messages (Claim Check Pattern):** While RabbitMQ's default `max_message_size` is 128 MB, pushing 20 MB payloads through any message broker causes head-of-line blocking, RAM exhaustion, and heartbeat timeouts. Instead, use the **Claim Check Pattern**:
  1. Upload the 20 MB file (e.g., PDF invoice or bulk export) to **Object Storage (S3/GCS)**.
  2. Publish a lightweight **< 1 KB pointer message** (`{ "order_id": "...", "payload_uri": "s3://..." }`) to RabbitMQ.
  3. The consumer reads the pointer and streams the payload directly from S3.

### 3. 12:00 AM Black Friday / Flash-Sale Playbook

Reactive autoscaling is too slow for a sudden midnight spike. Handle 12 AM drops in three phases:

1. **Pre-Warm (Before 11:30 PM):** Scheduled pre-scaling of pods to $10\times\text{--}20\times$ capacity; pre-warm CDN edge caches and Redis catalog keys; pre-load flash-sale inventory into **Redis logical buckets** (`SKU#0`...`SKU#9`).
2. **Shape Edge Traffic (At 12:00 AM):** Route burst traffic through a **Virtual Waiting Room** at the CDN edge to meter users into checkout at a rate Payment Gateways can sustain.
3. **Protect Checkout:** Use **Redis Lua scripts** to reject out-of-stock requests in $< 1\text{ ms}$; enable **feature-flag load shedding** to disable non-critical UI (Recommendations, Reviews, Order History) so 100% of capacity serves Checkout; offload Notifications, Billing, and Shipment to async queues.