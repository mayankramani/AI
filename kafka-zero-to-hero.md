# Apache Kafka — Zero to Hero

> Kafka isn't a queue, a database, or "just a message broker." It's a **distributed, append-only commit log** that lets thousands of services exchange events in real time without ever talking to each other directly.

| Core Components | Visual Diagrams | Delivery Semantics | Real-World Examples |
| :---: | :---: | :---: | :---: |
| **9** | **20+** | **3** | **7+** |

## 01. What Is Apache Kafka? *(Beginner)*

Apache Kafka is an open-source **distributed event-streaming platform** (originally built at LinkedIn) that **creates** real-time event streams and lets downstream systems **process** them durably and in order.

```mermaid
flowchart LR
    M["Mobile App"] --> K["Apache Kafka<br/>Ordered Event Log<br/>(durable · distributed)"]
    P["Payments"] --> K
    W["Web Clicks"] --> K
    K --> F["Fraud Check"]
    K --> A["Analytics"]
    K --> D["Data Lake"]
```

- **Create real-time streams (ingest):** Rapidly funnels millions of events into an ordered log.
- **Process real-time streams (react):** Fraud checks, limit checks, and ledgers react instantly.
- **Distributed & durable:** Spread across brokers and persisted on disk so consumers can replay history.

## 02. Why Do We Need Kafka? *(Beginner)*

Without Kafka, direct service-to-service wiring creates schema chaos, protocol sprawl (HTTP/TCP/JDBC/gRPC), and **N × M connection explosion** (4 producers × 5 consumers = 20 fragile links). Kafka turns `N × M` into **`N + M`** through a single durable hub.

```mermaid
flowchart LR
    subgraph Without["Without Kafka — N x M Spaghetti (16 links)"]
        A1["Svc A"] --> E1["Svc E"]
        A1 --> F1["Svc F"]
        B1["Svc B"] --> E1
        B1 --> F1
    end

    subgraph With["With Kafka — N + M Hub (8 links)"]
        A2["Svc A"] --> KH["Kafka Hub"]
        B2["Svc B"] --> KH
        KH --> E2["Svc E"]
        KH --> F2["Svc F"]
    end
```

## 03. The Pub/Sub Model *(Beginner)*

Producers *publish* messages to a named **topic**; consumers *subscribe* to that topic and receive messages in real time — fan-out for free.

```mermaid
flowchart LR
    P1["Publisher 1"] --> T["Topic: 'payments'<br/>(named channel)"]
    P2["Publisher 2"] --> T
    T --> S1["Subscriber A"]
    T --> S2["Subscriber B"]
    T --> S3["Subscriber C"]
```

## 04. Kafka Architecture & Its 9 Components *(Intermediate)*

| # | Component | Role |
| :---: | :--- | :--- |
| **1** | **Producer** | Writes events to a topic; selects partition (by key or round-robin); configures durability (`acks`). |
| **2** | **Consumer** | Subscribes to topics, pulls messages via `poll()`, tracks progress via offsets. |
| **3** | **Broker** | Single Kafka server storing partitions on disk and serving reads/writes (leader for some, follower for others). |
| **4** | **Cluster** | Group of cooperating brokers delivering horizontal scale and fault tolerance. |
| **5** | **Topic** | Named category/channel organizing messages (e.g., `orders`, `clicks`, `logs`). |
| **6** | **Partition** | Ordered, immutable shard of a topic — the unit of parallelism. Ordering holds *within* a partition only. |
| **7** | **Offset** | Monotonically increasing sequence number (`0, 1, 2...`) per partition; enables crash recovery and replay. |
| **8** | **Consumer Group** | Cooperating consumers sharing partitions (max useful consumers = number of partitions). |
| **9** | **ZooKeeper / KRaft** | Cluster metadata coordinator. Modern Kafka replaces ZooKeeper with built-in **KRaft** (Raft quorum). |

## 05. Partitions, Keys & Ordering *(Intermediate)*

```mermaid
flowchart LR
    PR["Producer<br/>key = userId"] --> H["hash(key) % partitions"]
    H --> P0["P0: user 42 · user 42 · user 42 ->"]
    H --> P1["P1: user 7 · user 7 ->"]
    H --> P2["P2: user 99 · user 99 ->"]
```

- **With a key:** Same key always lands in the same partition → guaranteed **per-key ordering** (watch out for hot-key skew).
- **Without a key:** Round-robin spread → maximum throughput, no ordering guarantee.
- **Sticky count:** Adding partitions later changes key hashing and breaks existing per-key order — size for peak upfront.

## 06. Consumer Groups & Horizontal Scaling *(Intermediate)*

```mermaid
flowchart LR
    subgraph Topic["Topic: 'orders'"]
        P0["Partition 0"]
        P1["Partition 1"]
        P2["Partition 2"]
    end

    subgraph G1["Group: billing (Queue semantics — scales work)"]
        C1["C1"]
        C2["C2"]
        C3["C3"]
    end

    subgraph G2["Group: analytics (Broadcast — own full copy)"]
        CX["Consumer X"]
    end

    P0 --> C1
    P1 --> C2
    P2 --> C3
    P0 --> CX
    P1 --> CX
    P2 --> CX
```

- **Same group = Queue semantics:** Each partition goes to one consumer; extra consumers beyond partition count sit idle.
- **Different groups = Broadcast:** Each group gets an independent copy with its own offsets.

## 07. Replication & Fault Tolerance *(Advanced)*

```mermaid
flowchart LR
    P["Producer"] --> L["Leader — Broker 1<br/>Partition 0 (writable)"]
    L -- "replicate" --> F2["Follower — Broker 2"]
    L -- "replicate" --> F3["Follower — Broker 3"]
    L -. "In-Sync Replicas (ISR)<br/>acks=all waits for full ISR" .-> ISR["Failover: leader dies -> ISR follower promoted"]
```

| Setting | What It Does | Trade-Off |
| :--- | :--- | :--- |
| `replication.factor = 3` | Keeps 3 copies of each partition | Safe · 3× storage cost |
| `acks = 0` | Fire-and-forget | Fastest · can lose data |
| `acks = 1` | Wait for leader only | Balanced · loss if leader dies before replicating |
| `acks = all` | Wait for full ISR | Safest · highest latency |
| `min.insync.replicas = 2` | Reject writes if ISR < 2 | Durable · may block writes during outages |

## 08. Delivery Semantics *(Advanced)*

```mermaid
flowchart LR
    subgraph AM["At-most-once (<=1)"]
        AM1["commit offset"] --> AM2["process"]
    end
    subgraph AL["At-least-once (>=1)"]
        AL1["process"] --> AL2["commit offset"]
    end
    subgraph EO["Exactly-once (=1)"]
        EO1["process + commit in one transaction"]
    end
```

- **At-most-once:** Commit before processing → crash loses message (OK for telemetry/metrics).
- **At-least-once:** Commit after processing → crash causes duplicate; pair with idempotent handlers (common default).
- **Exactly-once (EOS):** Idempotent producer + transactions + `isolation.level=read_committed` (reserve for payments/ledgers).

## 09. System-Design Trade-Offs *(Advanced)*

| Decision | Lean This Way For… | …At the Cost Of |
| :--- | :--- | :--- |
| **More partitions** | Throughput & parallelism | More open files, slower failover, more rebalances |
| **Long retention** | Replayability & audit | Storage cost & larger blast radius |
| **Large batches / linger** | Throughput & compression | Higher per-message latency |
| **acks=all + RF=3** | Durability | Latency & 3× storage |
| **Compaction** | Latest-value state (changelogs) | Loses intermediate event history |

- Avoid treating Kafka as a queryable database, cramming unrelated events into one giant topic, or ignoring **consumer lag** (#1 health signal).

## 10. Real-World Examples *(Applied)*

1. **Payments & fraud detection (PayPal, Google Pay):** Keyed by `accountId`, `acks=all`, RF=3; `fraud`, `limits`, and `ledger` groups consume independently and commit after processing.
2. **Ride-hailing dispatch (Uber):** Geo-partitioned driver GPS pings feeding matching, surge pricing, and ETA.
3. **Streaming recommendations (Netflix):** High-volume play/pause clickstreams.
4. **Activity feeds (LinkedIn):** Fan-out to feed builders and push notifications.
5. **Log & metrics aggregation:** Unkeyed high-throughput buffer into Elasticsearch and data lakes.
6. **E-commerce order choreography (Shopify, Walmart):** `order_placed` triggers inventory, payment, shipping, and email.
7. **IoT & sensor telemetry:** Windowed anomaly detection and predictive maintenance.

## 11. Expert Tier — Beyond the Core

```mermaid
flowchart LR
    DB["DB (CDC)"] --> CI["Kafka Connect<br/>(Source)"]
    APP["Apps / Services"] --> CI
    IOT["IoT Devices"] --> CI
    CI --> KC["Kafka Core<br/>topics · partitions<br/>KRaft · RF=3"]
    KC <--> KS["Kafka Streams<br/>join · window · agg"]
    KC --> CO["Kafka Connect<br/>(Sink)"]
    CO --> S3["Data Lake / S3"]
    CO --> ES["Elasticsearch"]
    CO --> WH["Warehouse"]
```

```java
// Kafka Streams stateful word count
StreamsBuilder builder = new StreamsBuilder();
KStream<String, String> lines = builder.stream("text-input");
lines
  .flatMapValues(line -> Arrays.asList(line.toLowerCase().split("\\W+")))
  .groupBy((key, word) -> word)
  .count()
  .toStream()
  .to("word-counts");
new KafkaStreams(builder.build(), props).start();
```

Key ecosystem pillars: **Kafka Connect** (CDC/sinks), **Kafka Streams & ksqlDB**, **KRaft**, **Tiered Storage** (offload old segments to S3/GCS), **Schema Registry**, and **MirrorMaker** (geo-replication).

## 12. Production Best Practices

Plan partitions for peak · Replicate ≥ 3 with `min.insync.replicas ≥ 2` · Make consumers idempotent · Monitor consumer lag · Use Schema Registry · Right-size retention/compaction · Never block inside `poll()` · Plan multi-region DR · Don't over-partition.

## 13. Rebalancing & Dynamic Partition Scaling *(Senior Deep Dive)*

```mermaid
flowchart LR
    subgraph Before["BEFORE (2 partitions)"]
        BP0["P0"] --> BC1["Consumer 1"]
        BP1["P1"] --> BC2["Consumer 2"]
    end
    REB["REBALANCE<br/>brief stop-the-world<br/>revoke & reassign"]
    subgraph After["AFTER (3 partitions)"]
        AP0["P0"] --> AC1["Consumer 1"]
        AP1["P1"] --> AC2["Consumer 2"]
        AP2["P2 (new, starts empty)"] --> AC3["Consumer 3"]
    end
    Before --> REB --> After
```

- Use **static membership** (`group.instance.id`) to prevent rebalance storms on rolling deploys, and prefer `CooperativeStickyAssignor` so only moving partitions are revoked.

## 14. Offset Management & Configuration

```mermaid
flowchart LR
    C["Consumer<br/>process -> commit"] --> PL["Partition Log<br/>[0] [1] [2] [3]"]
    PL --> CO["__consumer_offsets<br/>(internal compacted topic)<br/>group -> topic -> partition -> offset"]
```

```java
// Exactly-once consumer: read-committed + manual commit
props.put("enable.auto.commit", "false");
props.put("isolation.level", "read_committed");

while (running) {
    ConsumerRecords<String, String> recs = consumer.poll(Duration.ofMillis(100));
    for (ConsumerRecord<String, String> r : recs) {
        process(r); // idempotent business logic
    }
    consumer.commitSync(); // commit ONLY after success
}
```

## 15. The Controller — ZooKeeper vs. KRaft

```mermaid
flowchart TB
    subgraph ZK["Legacy · ZooKeeper"]
        ZKE["ZooKeeper Ensemble"] --> ZKC["Controller (a broker)"]
        ZKC --> ZB1["Broker 1"]
        ZKC --> ZB2["Broker 2"]
        ZKC --> ZB3["Broker 3"]
    end
    subgraph KR["Modern · KRaft (no external system)"]
        KRQ["Controller Quorum<br/>(Raft consensus · metadata log)"]
        KRQ --> KB1["Broker 1"]
        KRQ --> KB2["Broker 2"]
        KRQ --> KB3["Broker 3"]
    end
```

## 16. Schema Management & Evolution

| Compatibility Mode | Rule |
| :--- | :--- |
| **Backward** | Old consumer reads data written with NEW schema (add fields *with* defaults; remove optional fields). |
| **Forward** | New consumer reads data written with OLD schema (consumers can upgrade first). |
| **Full** | Both backward and forward — producers and consumers evolve independently. |

```json
{
  "type": "record",
  "name": "User",
  "fields": [
    { "name": "id", "type": "long" },
    { "name": "name", "type": "string" },
    { "name": "country", "type": "string", "default": "USA" }
  ]
}
```

## 17. Retention Policies & Log Compaction

```mermaid
flowchart LR
    B["BEFORE: [k1:v1] [k2:v1] [k1:v2] [k3:v1] [k1:v3]"] -- "compact" --> A["AFTER: [k2:v1] [k3:v1] [k1:v3 ✓]"]
```

- **Time/size retention** (`retention.ms`, `retention.bytes`) for replayable event logs; **log compaction** for latest-value state/changelogs; **tombstones** (`key` + `null` value) delete keys for GDPR compliance.

## 18. Security & Compliance

```mermaid
flowchart LR
    CL["Client"] --> TLS["1. TLS<br/>encrypt in transit"] --> SASL["2. SASL/SSL<br/>authenticate identity"] --> ACL["3. ACLs<br/>authorize topic access"] --> KT["Protected Kafka Topics"]
```

Combine encryption, authentication, fine-grained ACLs, audit logging, and retention-based deletion for GDPR/CCPA compliance.

## 19. Monitoring & Observability

```mermaid
flowchart LR
    B["Kafka Brokers<br/>(expose JMX)"] --> JE["JMX Exporter"] --> PR["Prometheus<br/>scrape + store"] --> GR["Grafana<br/>dashboards + alerts"]
```

Watch the four critical signals: **Consumer lag** (#1), **Under-replicated partitions** (durability risk), **Broker health** (CPU/mem/disk I/O), and **Partition distribution** (skew).
