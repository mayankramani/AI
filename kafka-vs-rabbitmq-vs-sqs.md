# Kafka vs. RabbitMQ vs. SQS — Messaging Trade-Offs

> **Three messaging systems. Three fundamentally different models.**
> Kafka is a **distributed append-only log**, RabbitMQ is a **routed message broker**, and Amazon SQS is a **fully managed queue**. They are not interchangeable — understanding the mental model makes every trade-off obvious.

| Messaging Systems | Visual Diagrams | Comparison Axes | Combined Architecture |
| :---: | :---: | :---: | :---: |
| **3** | **6** | **6+** | **1** |

## 01. Three Different Models

- **Apache Kafka (Distributed append-only log):** Messages are appended to ordered, immutable logs and retained until expiration. Consumers track their own offsets and can replay history.
- **RabbitMQ (Flexible routing broker):** Producers send to **exchanges**, exchanges route to **queues** via bindings, and push-based consumers receive messages. Once acked, the message is deleted.
- **Amazon SQS (Fully managed queue):** Producers send to a queue, consumers poll with a visibility timeout, and AWS handles durability, scaling, and availability with near-zero operational work.

### The Three Models Side by Side

```mermaid
flowchart TB
    subgraph Kafka["KAFKA · Append-Only Log (nothing deleted on read)"]
        KP["Producer"] --> KL["Log Offsets: [0] [1] [2] [3] ...<br/>immutable · retained"]
        KCA["Consumer A (offset 1)"] -. "pull" .-> KL
        KCB["Consumer B (offset 3)"] -. "pull / replay" .-> KL
    end

    subgraph Rabbit["RABBITMQ · Routed Broker (ack -> deleted)"]
        RP["Producer"] --> RE{"Exchange"}
        RE --> RQ1["queue.orders"] --> RW1["Worker 1"]
        RE --> RQ2["queue.email"] --> RW2["Worker 2"]
    end

    subgraph SQS["AMAZON SQS · Managed Queue (zero infra)"]
        SP["Producer"] --> SQ["SQS Queue (AWS-managed)<br/>visibility timeout hides msg"]
        SQ --> SC["Consumer (poll)"]
        SC -. "after N failures" .-> DLQ["Dead-Letter Queue"]
    end
```

### Side-by-Side Comparison

| Dimension | Apache Kafka | RabbitMQ | Amazon SQS |
| :--- | :--- | :--- | :--- |
| **Core model** | Distributed append-only log | Exchange → queue broker | Managed poll-based queue |
| **Retention / replay** | Retained · replayable | Deleted on ack | ≤ 14 days · no replay |
| **Delivery style** | Pull by offset | Push + ack | Poll + visibility timeout |
| **Ordering** | Per partition | Per queue (best-effort) | FIFO queue only |
| **Routing logic** | None (consumer filters) | Rich (direct / topic / fanout / headers) | None (pair with SNS) |
| **Throughput** | Very high (millions/s) | Tens of thousands/s/node | High · auto-scaling |
| **Ops burden** | Heavy (self-run) | Moderate | Near zero (managed) |
| **Best for** | Event streams, replay, analytics | Task routing, priority, low latency | AWS-native async work |

## 02. Apache Kafka — The Distributed Log

Each topic splits into **partitions** across brokers; a **partition key** keeps related messages ordered. Within a **consumer group**, each partition maps to one consumer; separate groups read the same stream independently at their own offsets.

```mermaid
flowchart LR
    P["Producer<br/>key -> partition"]
    subgraph Topic["TOPIC: orders (3 partitions, retained & replayable)"]
        P0["P0: [0][1][2]..."]
        P1["P1: [0][1]..."]
        P2["P2: [0][1][2]..."]
    end
    subgraph GroupA["Consumer Group A — order service"]
        C1["Consumer 1 (P0, P1)"]
        C2["Consumer 2 (P2)"]
    end
    subgraph GroupB["Consumer Group B — analytics (independent offsets)"]
        CB["Reads SAME stream from its own position"]
    end

    P --> P0
    P --> P1
    P --> P2
    P0 --> C1
    P1 --> C1
    P2 --> C2
    Topic --> CB
```

| Strengths | Weaknesses |
| :--- | :--- |
| Very high throughput (sequential I/O, batching, compression) | Operationally heavy to self-run (brokers, rebalancing, KRaft/ZK) |
| Messages retained — full history replay | No per-message routing — consumers filter themselves |
| Multiple independent consumer groups read the same feed | No native priority queues or per-message delay |
| Mature ecosystem: Kafka Streams, ksqlDB, Connect | Overkill for simple throwaway task queues |

> **Choose Kafka when:** You need replay, event sourcing, very high throughput, real-time stream processing, or many teams consuming the same feed independently.

## 03. RabbitMQ — The Flexible Broker

Producers publish to an **exchange**, which routes to queues via **bindings** (**Direct**: exact key; **Topic**: pattern like `order.*`; **Fanout**: broadcast; **Headers**: header attributes). Push-based delivery with per-message **ack** (crash before ack → requeued).

```mermaid
flowchart LR
    P["Producer<br/>routing key: order.paid"] -- "publish" --> EX{"Topic Exchange"}
    EX -- "binding: order.*" --> Q1["queue.orders"] -- "push" --> W1["Order Worker"]
    EX -- "binding: order.paid" --> Q2["queue.billing"] -- "push" --> W2["Billing Worker"]
    EX -- "binding: order.#" --> Q3["queue.audit"] -- "push" --> W3["Audit Worker"]
    W2 -. "ack -> delete (crash -> requeue)" .-> Q2
```

| Strengths | Weaknesses |
| :--- | :--- |
| Flexible routing via exchange types | Lower throughput than Kafka (tens of thousands msg/s/node) |
| Low per-message latency (push-based) | No replay — once acked, the message is gone |
| Native priority queues, per-message TTL, delayed delivery | Throughput drops when queues grow very deep |
| Multi-protocol (AMQP, MQTT, STOMP) + management UI | Clustering and quorum queues add operational complexity |

> **Choose RabbitMQ when:** You need flexible routing, priority queues, request-reply, per-message delays, or low latency for individual work items.

## 04. Amazon SQS — The Managed Queue

No brokers or clusters to manage. When a consumer polls a message, SQS hides it for the **visibility timeout**. Success → consumer deletes it. Crash → timeout expires and the message reappears. After N failures, it moves to a **dead-letter queue (DLQ)**.

```mermaid
flowchart LR
    P["Producer"] -- "send" --> SQ["SQS Queue (AWS-managed)<br/>Standard (high throughput) /<br/>FIFO (ordered + dedup)"]
    SQ -- "receive (hides via visibility timeout)" --> C["Consumer<br/>poll -> process"]
    C -. "delete on success" .-> SQ
    C -. "after N failed retries" .-> DLQ["Dead-Letter Queue"]
```

| Strengths | Weaknesses |
| :--- | :--- |
| Zero infrastructure to manage | AWS-only (no cloud/on-prem portability) |
| Auto-scales and absorbs traffic spikes | No replay; 14-day maximum retention |
| Deep AWS integration (Lambda, SNS, S3, CloudWatch) | No built-in routing (pair with SNS for fan-out) |
| Pay-per-request pricing with no idle cost | 256 KB message limit; FIFO throughput capped |

> **Choose SQS when:** You are on AWS and want reliable async processing (serverless, bursty jobs) with near-zero operational overhead.

## 05. Choosing the Right One

```mermaid
flowchart LR
    Q1{"Need replay / history<br/>or many consumers?"}
    Q1 -- "YES" --> K["Apache Kafka<br/>streams · replay · scale"]
    Q1 -- "NO" --> Q2{"Need routing / priority<br/>/ low latency?"}
    Q2 -- "YES" --> R["RabbitMQ<br/>route to the right worker"]
    Q2 -- "NO" --> Q3{"On AWS & want<br/>zero ops?"}
    Q3 -- "YES" --> S["Amazon SQS<br/>managed async tasks"]
```

- **Don't use Kafka as a task queue** if messages are throwaway work items — partitions and rebalancing become pure overhead.
- **Don't expect replay from RabbitMQ or SQS** — both delete messages once processed.
- **Match ordering to the model:** Kafka orders per partition, SQS only in FIFO queues, RabbitMQ best-effort per queue.

## 06. Using Them Together

Mature architectures use **Kafka as the central event backbone** for analytics, search, and billing, plus a **bridge service** that forwards selected actionable events into **RabbitMQ** (routing/priority) or **SQS** (AWS-native Lambda/ECS tasks).

```mermaid
flowchart LR
    SVC["Services<br/>emit events"] --> K["Apache Kafka<br/>Event Backbone<br/>(durable · replayable)"]
    K --> ANA["Analytics · Search · Billing"]
    K --> BR["Bridge Service<br/>forward selected events"]
    BR --> RMQ["RabbitMQ<br/>routing · priority"] --> WP["Worker Pool"]
    BR --> SQS["Amazon SQS<br/>AWS-native tasks"] --> LMB["Lambda / ECS"]
```

> *"The question is rarely 'which one?' — it's 'which one for this message?' Kafka for the stream, RabbitMQ or SQS for the work it triggers."*
