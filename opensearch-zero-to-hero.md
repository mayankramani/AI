# OpenSearch — Zero to Hero

> OpenSearch is a distributed **search & analytics engine** built on Apache Lucene — a faster alternative to SQL text search, a **vector database** for semantic search & RAG, and a real-time log store.

| Sections | Node Roles | Vector Search | Ideal Shard Size |
| :---: | :---: | :---: | :---: |
| **14** | **4** | **k-NN / ANN** | **10–50 GB** |

## 01. What Is OpenSearch? *(Beginner)*

OpenSearch (Apache 2.0 fork of Elasticsearch 7.10.2) wraps **Apache Lucene** (inverted index, tokenization, segments, BM25 scoring) with distributed clustering, REST/DSL/SQL/PPL APIs, security, dashboards, and AI/vector capabilities.

```mermaid
flowchart TB
    D["Distributed Cluster<br/>shards · replicas · horizontal scaling"] --> L["Apache Lucene<br/>inverted index · tokenization · segments · BM25"]
    A["APIs & Query<br/>REST · Query DSL · SQL · PPL"] --> L
    E["Enterprise + AI<br/>security · dashboards · vector · observability"] --> L
```

## 02. Index & Shards *(Beginner)*

An **index** is a collection of JSON documents split into **primary shards** (fixed at creation) and **replica shards** (adjustable live).

```mermaid
flowchart LR
    IDX["Index: 'orders'<br/>30 GB of documents"] --> P1["Primary 1 (~10 GB)"]
    IDX --> P2["Primary 2 (~10 GB)"]
    IDX --> P3["Primary 3 (~10 GB)"]
    P1 --> PAR["Searched in Parallel"]
    P2 --> PAR
    P3 --> PAR
```

## 03. Replicas *(Beginner)*

Each replica is a live copy of a primary shard placed on a **different node**, providing both **high availability** (instant promotion on node loss) and **read scaling** (queries hit primaries and replicas).

```mermaid
flowchart LR
    subgraph NA["Node A"]
        P1["Primary Shard 1"]
    end
    subgraph NB["Node B"]
        R1["Replica of Shard 1"]
    end
    P1 -- "replicated live" --> R1
```

## 04. Nodes & Their Roles *(Intermediate)*

1. **Master (Cluster Manager):** Tracks cluster state, shard placement, and index settings.
2. **Data Node:** Holds shards and executes indexing, search, and aggregations.
3. **Ingest Node:** Runs pre-indexing document pipelines (parsing, renaming, enrichment).
4. **Coordinator Node:** Receives queries, fans them out to data nodes, and merges partial results.

## 05. The Cluster *(Intermediate)*

A **cluster** groups nodes under a single namespace with automatic redundancy and failover.

```mermaid
flowchart TB
    subgraph Cluster["5-Node Cluster (single namespace)"]
        N1["Node 1 (Master)"]
        N2["Node 2 (Data)"]
        N3["Node 3 (Data)"]
        N4["Node 4 (Data)"]
        N5["Node 5 (Data)"]
    end
```

## 06. How Data Is Distributed *(Advanced)*

With **3 primaries + 1 replica** across 4 data nodes, OpenSearch places every primary and its replica on different nodes (leaving spare capacity to absorb failures):

```mermaid
flowchart LR
    subgraph N2["Node 2"]
        P1["P1 (primary)"]
        R3["R3 (replica)"]
    end
    subgraph N3["Node 3"]
        P2["P2 (primary)"]
        R1["R1 (replica)"]
    end
    subgraph N4["Node 4"]
        P3["P3 (primary)"]
        R2["R2 (replica)"]
    end
    subgraph N5["Node 5"]
        SP["Spare capacity<br/>(absorbs failed shards)"]
    end
```

## 07. OpenSearch vs. SQL Databases *(Advanced)*

```mermaid
flowchart LR
    subgraph SQL["SQL: LIKE '%fast%'"]
        S1["Scan row 1 -> row 2 -> row 3...<br/>O(n) full scan · no ranking"]
    end
    subgraph OS["OpenSearch: match 'fast'"]
        O1["Inverted Index: 'fast' -> [1, 7, 9]"] --> O2["O(1) lookup · ranked by BM25"]
    end
```

| Aspect | SQL Database | OpenSearch |
| :--- | :--- | :--- |
| **Data model** | Normalized rows & joins | Denormalized JSON documents |
| **Text search** | `LIKE` scan, no ranking | Inverted index + BM25 |
| **Scale** | Mostly vertical | Horizontal (shards) |
| **Analytics** | `GROUP BY` | Aggregations · facets · pipelines |
| **Consistency** | Strong / ACID | Near real-time (eventual) |
| **Best for** | Transactions, source of truth | Search, logs, analytics, vectors |

## 08. OpenSearch as a Vector Database *(Expert)*

OpenSearch stores dense embeddings and performs fast **k-NN / ANN search** (FAISS, Lucene, NMSLIB), **hybrid search** (BM25 + vector), **RAG retrieval**, and **scalar/1-bit quantization** to fit more vectors in RAM.

```mermaid
flowchart LR
    Q["Query: 'cheap laptop'"] --> ML["ML Model<br/>-> [0.2, 0.8, ...]"] --> VS["Vector Space (k-NN)<br/>matches 'budget notebook' & 'affordable PC'<br/>(ignores 'banana')"]
```

## 09. Near Real-Time Search *(Advanced)*

```mermaid
flowchart LR
    W["1. Index Doc (write)"] --> T["2. Translog<br/>(crash-safe)"] --> R["3. Refresh (~1s)"] --> S["4. Searchable<br/>(new segment)"] --> F["5. Flush<br/>(fsync durable)"]
```

## 10. Memory & Caching in RAM *(Advanced)*

> **Golden rule:** Allocate **~50% of RAM to the JVM heap** (staying **≤ 32 GB** to preserve compressed object pointers) and leave the other **~50% to the OS file-system cache** so hot Lucene segments stay in RAM.

```mermaid
flowchart TB
    subgraph RAM["Node — 64 GB RAM"]
        subgraph JVM["JVM Heap (~50%, <= 32 GB)"]
            QC["Query / Request Cache"]
            FD["Field Data Cache (bound it!)"]
        end
        subgraph OS["OS File-System Cache (~50%)"]
            SEG["Hot Lucene Segments in RAM<br/>(disk reads avoided -> fast search)"]
        end
    end
```

## 11. Replacing Redis — Cache the Whole Index in RAM *(Expert)*

```mermaid
flowchart LR
    subgraph Two["Redis + OpenSearch (2 systems)"]
        RD["Redis Cache<br/>(results only, must invalidate)"] -- "miss" --> OS1["OpenSearch"] --> DSK["Disk"]
    end
    subgraph One["OpenSearch RAM-Resident Index (1 system)"]
        OS2["Whole Index in OS File Cache (RAM)<br/>every query served from RAM · zero invalidation"]
    end
```

- Size per-node RAM ≥ shard size, warm caches on restart, and quantize vectors. (Redis still wins for pure key-value counters and session stores.)

## 12. AWS Graviton — Better Memory per Dollar *(Advanced)*

ARM-based **AWS Graviton** instances offer higher memory bandwidth and more cores per dollar, giving a larger OS file cache for the same spend so searches stay hot in RAM.

## 13. Right-Sizing Shards *(Expert)*

Aim for **10–50 GB per shard**. Too many small shards exhaust JVM heap with metadata.

| Config (20 GB index) | Primaries | Replicas | Total Shards | Data / Shard | Verdict |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Before** | 5 | 2 | 15 | ~1.3 GB | Too small (heap waste) |
| **After (reindexed)** | 2 | 1 | 4 | ~10 GB | Balanced (healthy JVM) |

## 14. Key Takeaways

Right-size shards (10–50 GB) · Give 50% RAM to heap (≤ 32 GB) and 50% to OS cache · Minimize tiny shards · Reindex for primary changes, update replicas live · Bound field data · Spread primaries and replicas across nodes · Monitor shard skew · Use Graviton for cache-heavy workloads.
