# Knowledge Graphs — Beginner to Staff Engineer

> **From connected facts to trusted AI systems.**
> A spreadsheet tells you what was ordered. A graph connects **who ordered it, who supplied it, and who is affected when it fails**. Start with one product recall, then scale the same ideas to **GraphRAG, agent memory, and ontology-driven operations**.

| Sections | Graph Roles | Code Examples | Production Case |
| :---: | :---: | :---: | :---: |
| **12** | **3** | **8** | **1** |

---

## 00. What Is a Knowledge Graph? *(Beginner)*

A knowledge graph represents **entities, their attributes, and meaningful relationships** in a domain. Shared identifiers and vocabulary connect facts across sources. It is a data representation, not an AI model; neither an LLM nor OWL is mandatory.

### Beginner Mental Model: A Labelled Map

Think of a city map. Places are **entities**, roads are **relationships**, and signs tell you what each road means. A relational table often asks, *"Which row contains this value?"* A knowledge graph asks, *"What is this entity connected to, how, and why does that connection matter?"*

| Subject | Predicate | Object |
| :--- | :--- | :--- |
| `Asha` | `PLACED` | `Order O17` |

```mermaid
flowchart LR
    S["Subject: Asha"] -- "PLACED" --> O["Object: Order O17"]
```

A **triple** is one small fact. Many triples sharing stable IDs become a graph that people, applications, and AI agents can query consistently.

### One Connected Story: A Battery Recall

The interactive diagram below combines all three views of the battery recall graph: **Stored Facts**, **Recall Impact** (highlighted red query path), and **Inferred Type** (dashed green RDFS/OWL entailment edge).

```mermaid
flowchart LR
    A["Asha<br/>(Customer / C7)"]
    O["O17<br/>(Order)"]
    B["B42<br/>(Battery instance<br/>status = recalled)"]
    S["Northstar<br/>(Supplier / S9)"]
    BC["Battery<br/>(Class)"]
    PC["Product<br/>(Class)"]

    A == "PLACED (recall path)" ==> O
    O == "CONTAINS (recall path)" ==> B
    B == "SUPPLIED_BY (recall path)" ==> S
    B -- "type" --> BC
    BC -- "subClassOf" --> PC
    B -. "inferred type (RDFS/OWL)" .-> PC

    style A fill:#0369a1,color:#fff
    style O fill:#087f72,color:#fff
    style B fill:#b45309,color:#fff
    style S fill:#be123c,color:#fff
    style BC fill:#b45309,color:#fff
    style PC fill:#087f72,color:#fff
```

- **Facts view:** Stored facts: Asha placed O17; O17 contains B42; B42 is supplied by Northstar. The ontology says every Battery is a Product.
- **Recall impact view (query result, not OWL inference):** B42 is recalled, so Asha is affected via order O17. The highlighted path explains exposure; it does not prove the supplier caused the defect.
- **Inferred type view (RDFS/OWL reasoning):** B42 is a Battery, and Battery is a subclass of Product. With the corresponding RDFS/OWL axioms and reasoning enabled, B42 is also a Product.

### Core Building Blocks

| Concept | Example & Explanation |
| :--- | :--- |
| **Entity** | `B42` identifies a particular battery. Names can change; its stable identifier should not. |
| **Relationship** | `O17 CONTAINS B42` has a direction and a meaning, unlike an unlabeled line. |
| **Attribute** | `B42.status = "recalled"` is a value attached to an entity. |
| **Knowledge** | Facts + shared meaning + evidence let multiple systems ask the same question consistently. |

> **Note:** **Not every graph is a knowledge graph.** A network diagram can show connectivity without explaining domain meaning. A graph database stores connected data; a knowledge graph adds the domain vocabulary and identity conventions. A relational database can also store graph-shaped knowledge.

---

## 01. Why Connect Knowledge? *(Beginner)*

The hard question is often not *"find this record"* but *"follow this relationship across systems and explain the result."*

| Before: Three Disconnected Systems | After: One Shared Relationship Model |
| :--- | :--- |
| CRM calls the customer `C7`. | Source IDs map to canonical customer and product IDs. |
| Orders store `customer_id=C7` and `sku=B42`. | Typed edges connect customers, orders, and suppliers. |
| Supplier records name the battery differently. | A query returns affected customers and the path explaining why. |
| Someone manually reconciles IDs before a recall. | Evidence remains linked to each source record. |

**The benefit is semantic integration, not automatically faster queries.** SQL joins can answer the same recall question. A graph model is attractive when evolving relationships and repeated multi-hop questions dominate the workload.

---

## 02. What Problems Does It Solve? *(Mid-level)*

| Problem | Connected Question | Boundary |
| :--- | :--- | :--- |
| **Data silos / customer 360** | Which tickets, orders, and accounts belong to this customer? | Wrong entity merges contaminate every downstream answer. |
| **Supply-chain impact** | Which customers depend on a recalled component? | Missing supplier links hide real exposure. |
| **Fraud investigation** | Which accounts share devices, addresses, or payment instruments? | A shared device is a signal, not proof of fraud. |
| **Recommendations** | What do people with related interests buy? | Cold start, privacy, and popularity bias still matter. |
| **Software / data lineage** | Which dashboards or services break if this dependency changes? | Stale dependency ingestion produces stale impact analysis. |
| **Incident root-cause analysis** | Which deployment, owner, alert, and prior incident connect to this regression? | Correlation is a hypothesis; engineers still verify causality. |
| **AI grounding** | Which evidence connects a supplier to an affected customer? | Retrieved graph facts can be incorrect; generation can still hallucinate. |

> **Prefer simpler tools** for basic CRUD, fixed reporting joins, or document lookup with little relational reasoning. Knowledge graphs do not fix poor source quality, eliminate ETL, or replace all databases.

---

## 03. How Do You Build and Use One? *(Mid-level)*

Start with a question, not a warehouse-sized graph. *"Who bought battery B42?"* gives you a small, testable first slice.

### Knowledge Graph Construction Pipeline

```mermaid
flowchart LR
    M["1 / Model<br/>Define Customer, Order,<br/>Product, Supplier &<br/>relationship meanings"]
    R["2 / Resolve<br/>Map source IDs to canonical IDs;<br/>review uncertain matches<br/>rather than silently merging"]
    I["3 / Ingest<br/>Validate facts, preserve evidence,<br/>upsert nodes & edges from<br/>APIs, CDC, or files"]
    S["4 / Serve<br/>Query bounded paths,<br/>return evidence, measure quality,<br/>handle updates & deletions"]

    M --> R --> I --> S
```

### Five-Step Implementation Approach

1. **Write competency questions:** Who bought B42, who supplied it, and can we explain each answer?
2. **Choose a representation:** Property graph for application traversal; RDF for standard vocabulary exchange and semantic tooling.
3. **Attach provenance:** Source record, observed time, valid time, tenant, and extraction confidence where applicable. Confidence is not proof.
4. **Test the slice:** Expected customer Asha; ingest twice without duplication; quarantine a relationship whose product is missing; remove deleted source facts.
5. **Expand only after measuring value:** Add related questions, not every available dataset.

---

## 04. Ontology: Give the Graph a Shared Meaning *(Mid-level to Senior)*

An ontology defines concepts, relationships, and formal statements about a domain. A taxonomy is only a hierarchy; an ontology can also express property meanings, equivalence, disjointness, and other axioms.

### Schema (TBox) vs. Instances (ABox)

```mermaid
flowchart TB
    subgraph TBox["Schema / TBox — What kinds of things exist?"]
        CustClass["Customer"] -- "placed" --> OrdClass["Order"]
        OrdClass -- "contains" --> ProdClass["Product"]
        ProdClass -- "suppliedBy" --> SupClass["Supplier"]
        BatClass["Battery"] -- "subClassOf" --> ProdClass
    end

    subgraph ABox["Instances / ABox — What do we know?"]
        Asha["Asha"] -- "placed" --> O17["O17"]
        O17 -- "contains" --> B42["B42"]
    end

    Asha -. "type" .-> CustClass
    O17 -. "type" .-> OrdClass
    B42 -. "type" .-> BatClass
```

| Layer | Statements |
| :--- | :--- |
| **Schema / TBox** *(what kinds of things exist?)* | `Battery subClassOf Product`<br>`placed: Customer to Order`<br>`contains: Order to Product`<br>`suppliedBy: Product to Supplier` |
| **Instances / ABox** *(what do we know?)* | `Asha type Customer`<br>`Asha placed O17`<br>`O17 contains B42`<br>`B42 type Battery` |

**Practical workflow:** Agree on names with domain experts, reuse appropriate vocabularies, assign stable IRIs, model a few examples in [Protégé](https://protege.stanford.edu/), test competency questions and reasoning, then version and review ontology changes like API contracts.

> **Keep "is a" separate from "part of".** Battery is a kind of Product. Battery is not a subclass of Order merely because an order contains it. Formal semantics also do not arise automatically from Neo4j labels.

---

## 05. Neo4j: Store and Traverse a Property Graph *(Senior Engineer)*

Neo4j stores nodes with labels and properties, plus directed, typed relationships that can also have properties. Cypher describes the pattern you want to match.

**Mini lab:** Use a disposable Neo4j database and its query editor. Execute these statements in order. This is an illustrative dataset, not a live database connection.

### Step 1: Create Uniqueness Constraints

```cypher
CREATE CONSTRAINT customer_id IF NOT EXISTS
FOR (customer:Customer) REQUIRE customer.id IS UNIQUE;
CREATE CONSTRAINT order_id IF NOT EXISTS
FOR (order:Order) REQUIRE order.id IS UNIQUE;
CREATE CONSTRAINT product_id IF NOT EXISTS
FOR (product:Product) REQUIRE product.id IS UNIQUE;
CREATE CONSTRAINT supplier_id IF NOT EXISTS
FOR (supplier:Supplier) REQUIRE supplier.id IS UNIQUE;
```

### Step 2: Upsert Nodes and Relationships

```cypher
MERGE (customer:Customer {id:'C7'}) SET customer.name='Asha'
MERGE (order:Order {id:'O17'})
MERGE (product:Product {id:'B42'})
SET product:Battery, product.status='recalled'
MERGE (supplier:Supplier {id:'S9'}) SET supplier.name='Northstar'
MERGE (customer)-[:PLACED]->(order)
MERGE (order)-[:CONTAINS]->(product)
MERGE (product)-[:SUPPLIED_BY]->(supplier);
```

### Step 3: Query the Recall Path

```cypher
MATCH path = (customer:Customer)-[:PLACED]->(:Order)
  -[:CONTAINS]->(product:Product {id:'B42'})
  -[:SUPPLIED_BY]->(supplier:Supplier)
WHERE product.status = 'recalled'
RETURN DISTINCT customer.name AS affectedCustomer,
  supplier.name AS supplier, path;
```

**Expected result:** Asha, Northstar, and the three-edge evidence path. This is graph pattern matching, not OWL reasoning. The lab explicitly gives B42 both labels; Neo4j does not infer Product from Battery.

> **Production note:** Bind user values as parameters such as `$productId`; include tenant scope in IDs, constraints, and queries; inspect query plans; bound expansion and timeouts. A final `LIMIT` alone does not guarantee cheap traversal. Use `MERGE` with stable keys and constraints, not mutable names.

---

## 06. RDF + OWL: Represent Facts and Infer Meaning *(Senior Engineer)*

**RDF** represents subject-predicate-object triples. **Turtle** is a readable serialization. **OWL** expresses ontology axioms. **SPARQL** queries RDF. These are complementary roles, not four competing databases.

### Turtle (RDF + OWL)

```turtle
@prefix ex: <https://example.org/recall/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
ex:Product a owl:Class .
ex:Battery a owl:Class ; rdfs:subClassOf ex:Product .
ex:Order a owl:Class .
ex:contains a owl:ObjectProperty ;
  rdfs:domain ex:Order ; rdfs:range ex:Product .
ex:B42 a ex:Battery .
ex:O17 ex:contains ex:B42 .
```

**Reasoning result:** From `B42` being a `Battery` and `Battery` being a subclass of `Product`, a reasoner can infer `B42 type Product`. This subclass inference is already supported by RDFS; OWL enables richer statements such as disjoint classes, inverse properties, and restrictions.

### SPARQL Query

```sparql
PREFIX ex: <https://example.org/recall/>
SELECT ?product WHERE { ?product a ex:Product . }
```

This query returns `B42` **when inferred triples are materialized or the store uses an appropriate entailment regime**. Merely loading an OWL file does not guarantee reasoning is enabled. Import the Turtle into Protégé, run a compatible reasoner, inspect inferred types, and export or configure inference in your RDF store.

### Choose the Feature by Its Job

| Feature | Use It For | Important Distinction |
| :--- | :--- | :--- |
| **OWL subclass / equivalence** | Classify instances and align vocabularies. | Equivalence is stronger than similar wording. |
| **OWL domain / range** | Infer endpoint types from a property assertion. | They are not input validation checks. |
| **OWL disjointness** | Detect inconsistent class membership with a reasoner. | Not every pair of classes is implicitly disjoint. |
| **OWL sameAs** | Declare two identifiers denote the same individual. | Never use it for a merely probable entity match. |
| **SHACL / DB constraints** | Validate required values, types, and cardinality in data. | Validation and logical inference are separate jobs. |

> **Open world:** A missing supplier fact means *"unknown,"* not *"no supplier."* OWL does not assume different names always identify different individuals. Cardinality axioms may imply identity or existence rather than reject an incomplete record. Use SHACL for data validation. Choose OWL EL, QL, or RL according to required expressiveness and supported tooling; richer reasoning can cost more.

**Neo4j and OWL together?** Possible, but not automatic: define explicit mappings for IRIs, classes, predicates, literals, and provenance. Use an external reasoner or a supported integration for the semantics you require; importing triples into a property graph is not full OWL reasoning.

---

## 07. Knowledge Graphs in AI and GraphRAG *(Senior Engineer / AI)*

Vector retrieval finds similar passages. Graph retrieval follows explicit relationships. Combining them can help answer questions whose evidence is scattered across documents.

### Graph-Grounded AI Retrieval Pipeline

```mermaid
flowchart LR
    Q["1. Question<br/>'Which customers are exposed to<br/>Northstar's recalled battery?'"]
    R["2. Retrieve<br/>Resolve Northstar; follow permitted<br/>supplier, product, order, and<br/>customer links"]
    G["3. Ground<br/>Join paths with source passages,<br/>timestamps, and authorization-<br/>filtered evidence"]
    A["4. Answer<br/>Generate a cited explanation, or<br/>abstain when evidence is missing<br/>or contradictory"]

    Q --> R --> G --> A
```

### Generic Graph-Augmented RAG vs. Microsoft GraphRAG

| Generic Graph-Augmented RAG | Microsoft GraphRAG's Approach |
| :--- | :--- |
| Entity lookup, bounded neighborhood traversal, and optional vector search. | Extract entities and relationships from text units. |
| Good for entity-specific questions and connected evidence. | Cluster the graph and generate community reports. |
| Use read-only, allowlisted query templates for sensitive data. | Local search uses entity context; global search uses community reports for corpus-wide questions. |

### Hybrid Retrieval: Meaning Plus Structure

A vector index finds passages that *look similar* to the question. Graph traversal then follows explicit links such as previous/next chunk, mentioned entity, owner, supplier, or source document. This helps when the answer is connected to the passage but not textually similar to the question.

```cypher
CREATE VECTOR INDEX chunk_embeddings IF NOT EXISTS
FOR (chunk:Chunk) ON (chunk.embedding)
OPTIONS {indexConfig: {
  `vector.dimensions`: 1536,
  `vector.similarity_function`: 'cosine'
}};

CALL db.index.vector.queryNodes('chunk_embeddings', 5, $questionEmbedding)
YIELD node AS hit, score
MATCH (hit)-[:NEXT*0..2]->(window:Chunk)
OPTIONAL MATCH (window)-[:MENTIONS]->(entity)
RETURN hit.id, score, window.text, collect(DISTINCT entity.id) AS entities
ORDER BY score DESC, window.sequence ASC;
```

*Illustrative Neo4j pattern: generate `$questionEmbedding` with the same model used for chunks. Use the vector dimension and similarity function required by that model.*

### How LLMs and Knowledge Graphs Strengthen Each Other

| Direction | Useful Pattern | Required Guardrail |
| :--- | :--- | :--- |
| **LLM to graph** | Extract candidate entities and relationships from text. | Store as claims with source spans until validated. |
| **LLM to graph** | Translate a natural-language question into a graph query. | Use read-only, allowlisted query templates and parameters. |
| **Graph to LLM** | Provide connected facts, paths, and citations as context. | Filter by tenant, purpose, freshness, and authority first. |
| **Graph to LLM** | Check an answer against governed facts. | Missing facts are unknown, not automatically false. |

**Knowledge graph != GraphRAG != graph neural network.** The graph is the representation; GraphRAG is a retrieval/generation approach; a GNN learns from graph structure. None requires the other. OWL entailment is formal logic, unlike an LLM's probabilistic explanation.

> **Measure before adopting:** Compare against keyword/vector RAG using the same questions and evidence. Track answer correctness, citation support, retrieval recall, latency, and indexing cost. Extraction can invent edges; summaries can become stale; graph construction and refresh can be expensive. Apply access control before traversal, retrieval, and summarization, including derived community reports.

---

## 08. Knowledge, Memory, and Context Graphs *(Staff Engineer / Agentic AI)*

These are architectural roles, not necessarily three databases. They can share canonical IDs while carrying different authority, lifecycle, write paths, and scope.

### Three Graph Roles in One Architecture

| Role | Represents | Who Writes It? | Lifecycle | Recall Example |
| :--- | :--- | :--- | :--- | :--- |
| **Knowledge graph** | Governed enterprise meaning: canonical entities, accepted relationships, and rules. | Authoritative pipelines and reviewed decisions. | Long-lived, versioned, and owned. | B42 is supplied by Northstar and is subject to recall policy R7. |
| **Memory graph** | Retained experience: episodes, claims, tool calls, decisions, outcomes, and feedback. | Agents, workflows, and humans through a controlled write path. | Scoped, retained, corrected, or forgotten by policy. | An agent previously proposed the wrong supplier; an analyst rejected it. |
| **Context graph** | The evidence selected for one actor, task, purpose, and point in time. | Context assembly at runtime. | Usually temporary; snapshot only for audit or replay. | Current recall path, valid supplier, one rejected claim, and allowed evidence. |

### From Extracted Claim to Governed Knowledge

```mermaid
flowchart LR
    Obs["1. Observe<br/>Record what a source,<br/>tool, or user presented"]
    Clm["2. Claim<br/>Store proposed fact with<br/>source spans, extractor<br/>version & confidence"]
    Val["3. Validate<br/>Check identity, schema,<br/>evidence, policy,<br/>and conflicts"]
    Dec["4. Decide<br/>Approve, reject, or quarantine;<br/>retain rejection as<br/>negative knowledge"]

    Obs --> Clm --> Val --> Dec
```

### Graph Pattern: Claim Review

```mermaid
flowchart LR
    AD["(:AnalystDecision)"] -- "REVIEWS" --> OC["(:OwnershipClaim)"]
    OC -- "SUBJECT" --> LE["(:LegalEntity)"]
    OC -- "OBJECT" --> P["(:Person)"]
    OC -- "WAS_DERIVED_FROM" --> SS["(:SourceSpan)"]
```

```cypher
(:OwnershipClaim)-[:SUBJECT]->(:LegalEntity)
(:OwnershipClaim)-[:OBJECT]->(:Person)
(:OwnershipClaim)-[:WAS_DERIVED_FROM]->(:SourceSpan)
(:AnalystDecision)-[:REVIEWS]->(:OwnershipClaim)
```

> **AI proposes. Systems validate. People decide. The graph records the decision.** An extracted edge and a governed edge may look identical unless authority, evidence, review state, and validity time are explicit.

### Memory Contract vs. Context Snapshot for Audit

| Memory Contract | Context Snapshot for Audit |
| :--- | :--- |
| Stable ID, controlled memory type, authenticated origin, and provenance. | Exact source versions and graph assertions selected. |
| User, case, tenant, or application scope. | Policy, semantic-contract, retrieval, and filtering versions. |
| Valid time and transaction time. | Actor, task, purpose, and access decisions. |
| Separate lifecycle, validation, authority, permitted use, and retention. | Stable content, not only mutable node IDs. |

**Use a graph only when it pays for itself:** Multi-hop relationships, changing identities, temporal validity, provenance, previous outcomes, or multiple applications must materially improve retrieval or action. A profile table, event log, document store, or vector index may be enough for simpler memory.

---

## 09. Netflix: Ontology-Driven Observability *(Staff Case Study)*

Netflix described a knowledge graph that connects metrics, events, logs, traces, deployments, alerts, incidents, ownership, and incident discussion so engineers and agents can investigate regressions with shared context.

| The Problem | The Architecture |
| :--- | :--- |
| Each observability tool was coherent internally but isolated externally. | An Observability Ontology defines shared types, properties, and relationships. |
| The same thing could be an application, service, or cluster in different systems. | RDF, OWL, SHACL, and SPARQL provide data model, ontology, validation, and query standards. |
| Engineers spent investigation time reconstructing ownership, releases, dependencies, and prior incidents. | Enrichers turn noisy inputs into typed triples that downstream specialists can read. |

### Cross-Tool SPARQL Query Shape

```sparql
PREFIX ops: <https://example.org/ops#>
SELECT ?incident ?application WHERE {
  ?application a ops:Application ;
    ops:ownedBy "Team Bedrock" ;
    ops:deployedIn "us-east-1" .
  ?incident a ops:Incident ;
    ops:affects ?application .
}
```

*Illustrative SPARQL showing the cross-tool question shape. Production namespaces and predicates would be defined by the organization's ontology.*

### Netflix Knowledge Flywheel

```mermaid
flowchart LR
    Obs["1. Observe<br/>Collect telemetry, alerts,<br/>deployments, incidents,<br/>and discussions"]
    Enr["2. Enrich<br/>Emit typed triples under<br/>strict naming and<br/>type rules"]
    Inf["3. Infer<br/>Find evidence-backed<br/>correlation or causal<br/>hypotheses"]
    Adp["4. Adapt<br/>Promote reviewed patterns<br/>into future detection<br/>and analysis"]

    Obs --> Enr --> Inf --> Adp
    Adp -. "feeds back into detection" .-> Obs
```

### Staff-Level Lessons from Ontology-Driven Observability

| Design Choice | Why It Matters | Apply It in Your System |
| :--- | :--- | :--- |
| **Model identity first** | Unvalidated strings create fake applications and broken joins. | Validate each entity kind against one authoritative catalog. |
| **Avoid ambiguous generic types** | A broad Service type can mean different things across tools. | Use precise classes and documented mappings. |
| **Constrain LLM output** | Free-form summaries cannot be trusted directly by a query engine. | Require enumerations, schemas, typed triples, and validation. |
| **Keep enrichment ordered and best-effort** | A slow source should degrade freshness, not block the graph. | Track partial harvests, source freshness, and enrichment order. |
| **Cap dependency hubs** | Popular services can dominate traversal and ranking. | Set degree limits, hop budgets, and hub-aware scoring. |
| **Store evidence with hypotheses** | Correlations can be wrong during incident response. | Return confidence, contributing records, and time windows. |
| **Treat ontology as code** | Shared semantics become a cross-team API. | Version, review, test, and migrate ontology changes. |

> **Important boundary:** A graph can assemble context and rank hypotheses, but humans still approve high-impact changes. In Netflix's reported design, weak correlation chains below a confidence threshold are discarded and retained chains keep their supporting graph records.

---

## 10. Design the System Around Trust *(Senior / Staff Engineer)*

The staff-level challenge is not drawing more nodes. It is keeping meaning, evidence, permissions, and operations correct as teams and data evolve.

### Architecture Decisions and Failure Modes

| Decision | Guardrail | Failure to Test |
| :--- | :--- | :--- |
| **System of record** | Keep source ownership explicit; start with a rebuildable graph projection. | CDC replay creates duplicates or misses tombstones. |
| **Entity resolution** | Canonical IDs, reversible merges, reviewed match thresholds. | Two people with the same name become one customer. |
| **Temporal truth** | Distinguish valid time from observation time; retain claim provenance. | An old supplier edge answers a current recall incorrectly. |
| **Ontology evolution** | Version mappings; test competency questions and semantic diffs. | A new domain axiom unexpectedly classifies existing nodes. |
| **AI-generated facts** | Write claims to quarantine; require evidence and validation before promotion. | An extracted relationship is treated as governed truth. |
| **Agent memory** | Authenticate writers, scope memories, retain rejections, and support forgetting. | A poisoned or superseded memory keeps influencing decisions. |
| **Scale / traversal** | Indexed starts, relationship filters, hop budgets, timeout and degree monitoring. | A high-degree hub explodes the result space. |
| **Security / deletion** | Tenant-aware traversal, evidence filtering, derived-data deletion, audit logs. | A path or community summary leaks another tenant's information. |
| **Reliability / cost** | Define freshness and latency SLOs; test restore, reindex, and degraded-mode behavior. | The graph is available but too stale to be trustworthy. |

### Choose the Smallest Sufficient Stack

- **SQL:** Stable joins and transactions.
- **Neo4j / property graph:** Relationship-centric application queries.
- **RDF store + ontology tooling:** Interoperable vocabularies and formal semantics.
- **Hybrid:** Only when evidence shows both requirements; account for mapping drift and dual-system operations.

### Learning Checkpoints

| Level | Checkpoint |
| :--- | :--- |
| **Beginner** | Draw the recall path and explain entity, edge, and attribute. |
| **Mid-level** | Model IDs and vocabulary; build a repeatable, validated ingestion slice. |
| **Senior** | Query Neo4j, verify OWL entailment, and evaluate hybrid vector-plus-graph retrieval. |
| **Staff** | Separate governed knowledge, memory, and context; defend the design with metrics, ownership, SLOs, and failure drills. |

### Frequently Asked Questions

**Does a knowledge graph remove hallucinations?**
No. It can provide structured, traceable evidence. Bad extraction, identity errors, missing facts, and unsupported generated claims still need detection and evaluation.

**Do I need Neo4j, RDF, and OWL all at once?**
No. Pick the representation and tools your questions require. A small property graph with an agreed vocabulary is a useful start; formal OWL reasoning is optional.

**What is a credible first production milestone?**
A single recall query with reviewed expected answers, source-linked paths, replay-safe ingestion, deletion handling, tenant isolation tests, and measured freshness and latency. Set acceptance thresholds with stakeholders before expanding.
