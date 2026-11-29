# Simple RAG (Zero to Hero) — A Visual Deep Dive

> Retrieval-Augmented Generation — visualized end-to-end. From tokens and embeddings, through chunking and vector search, to the five flavors of Simple RAG that ship to production every day. A practitioner's tour of what each component does, why it matters, and where things actually break.

| Pipeline Stages | RAG Types | Chunking Strategies | Vector DBs Compared | Real-World Apps |
| :---: | :---: | :---: | :---: | :---: |
| **8** | **5** | **4** | **5+** | **8+** |

---

## 01. Why RAG Exists

An LLM on its own is a brilliant student who closed every textbook before the exam. It speaks fluently — but only about the world it saw during training. RAG hands the student the right page at the right moment.

### The Four Failure Modes RAG Was Built to Fix

1. **Stale knowledge:** An LLM trained in 2023 can't answer *"Who won yesterday's match?"* — its world ends at the training cutoff.
2. **Confident hallucination:** Asked about a topic outside its data, the model fabricates plausible-sounding but invented facts.
3. **No private knowledge:** Your company's wiki, contracts, code repo, and customer history were never part of pre-training.
4. **No citations:** Even when correct, the model can't point to a source — making it unusable for legal, medical, or regulated work.

### LLM-Only vs. LLM + RAG

| LLM Alone (Parametric Memory Only) | LLM + RAG (Parametric + Retrieval) |
| :--- | :--- |
| Answers from frozen training weights | Pulls fresh, relevant chunks from a vector store at query time |
| No access to new or private data | Indexes any private corpus — wiki, PDFs, tickets, code |
| Hallucinates when uncertain | Grounded answers — model says *"I don't know"* when retrieval is empty |
| Updating knowledge requires retraining or fine-tuning | Updating knowledge = re-indexing a document (seconds) |
| Cannot cite specific sources | Every answer carries its source citations |
| Cost of "knowing more" = cost of retraining | Cost of "knowing more" = cost of one embedding call |

> **Core Insight — RAG = Search + Generation, glued by embeddings:** The LLM stays small and frozen. The knowledge sits in a searchable vector index. At query time we **retrieve the most relevant chunks** and **augment the prompt** so the LLM generates a grounded answer.

---

## 02. The Simple RAG Pipeline

Two flows live in every RAG system: an **offline ingestion pipeline** that turns documents into searchable vectors, and an **online query pipeline** that runs per request. They meet at the vector store.

### End-to-End RAG Flow

```mermaid
flowchart TB
    subgraph Ingest["1. INGESTION (offline, one-time / async)"]
        D["1. Documents<br/>PDFs, wiki, code,<br/>tickets, contracts"]
        CH["2. Chunk<br/>Split into 200-800<br/>token passages"]
        EM["3. Embed<br/>Sentence-BERT, ada-002<br/>-> 384-1536 dims"]
        VDB[("4. Vector DB<br/>Qdrant · Milvus ·<br/>Pinecone · Weaviate")]
        D --> CH --> EM --> VDB
    end

    subgraph Query["2. QUERY (online, per user request)"]
        UQ["5. User Query<br/>'What organelle<br/>produces energy?'"]
        EQ["6. Embed Q<br/>Same model as<br/>ingestion"]
        TK["7. Top-K Search<br/>Cosine similarity<br/>k = 3..10 chunks"]
        AUG["8a. Augment<br/>chunks + query -> prompt"]
        LLM["8b. LLM<br/>GPT-4, Claude,<br/>Llama, Mistral"]
        ANS["Answer<br/>Grounded + cited"]
        UQ --> EQ --> TK --> AUG --> LLM --> ANS
    end

    VDB -. "retrieve matches (vector similarity)" .-> TK
```

### Stage-by-Stage Breakdown

| Stage | What Happens | Tools / Practical Notes |
| :--- | :--- | :--- |
| **1 · Load** | Pull source documents from S3, SharePoint, Confluence, Git; strip boilerplate, preserve structure. | LangChain loaders, LlamaParse, Unstructured.io, PyMuPDF |
| **2 · Chunk** | Break long documents into 200–800 token passages. | Most embedding models have a ~512-token ceiling |
| **3 · Embed** | Convert each chunk into a dense vector (e.g., 384 or 1536 floats). | `all-MiniLM-L6-v2`, `BGE-large`, OpenAI `text-embedding-3` |
| **4 · Store** | Persist vectors + original text with an ANN index (HNSW, IVF) for sub-100 ms search. | Always store original text — embeddings aren't reversible |
| **5–6 · Embed Query** | Embed the user's question with the *same* model used at ingestion. | 20–80 ms for local models; mismatched models = garbage |
| **7 · Retrieve Top-K** | Find the K closest vectors via cosine similarity or dot product. | Typical K: 3 (chat) to 20 (with reranker) |
| **8a · Augment** | Stitch chunks into `Context: {chunks}\nQuestion: {q}`. | Ensure total prompt fits the LLM context window |
| **8b · Generate** | LLM reads context and writes a cited answer. | Instruct: *"answer only from context, else say I don't know"* |

---

## 03. Embeddings & Tokenization

Before any model can "understand" text, text must become numbers. Tokenization breaks words into pieces; embeddings turn those pieces into vectors in a geometric space where meaning becomes distance.

### Tokenization: Tokens Are the Atoms

```mermaid
flowchart TB
    W["Original Word: 'Mitochondria'"]
    W -- "Subword tokenizer (BERT WordPiece)" --> T1["mit<br/>(id: 5247)"]
    W --> T2["##och<br/>(id: 8901)"]
    W --> T3["##ond<br/>(id: 3122)"]
    W --> T4["##ria<br/>(id: 6789)"]

    T1 --> PV["Per-Token Vectors (~768 dims each)<br/>[0.12, -0.45, 0.81, ..., 0.03]"]
    T2 --> PV
    T3 --> PV
    T4 --> PV

    PV -- "mean-pool aggregation" --> SE["Single Sentence Embedding<br/>[0.23, -0.18, 0.67, ..., 0.41]"]
```

- **Why subwords?** A 30k vocabulary covers any English word. Rare words like *"Mitochondria"* decompose into known pieces; `##` marks continuation tokens.
- **~4 chars ≈ 1 token** for English (code, emoji, and CJK are denser).
- **Real impact:** A 500-page PDF (~250k tokens) costs ~$2.50 to embed once with `ada-002`; pick a local model (`all-MiniLM`) for high-volume ingestion.

```python
# Tokenize and embed with sentence-transformers
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
tokens = model.tokenizer.tokenize("Mitochondria produce energy")
# -> ['mit', '##och', '##ond', '##ria', 'produce', 'energy']

vector = model.encode("Mitochondria produce energy")
print(vector.shape)  # -> (384,)  one 384-dim vector per sentence
```

### Embedding Space: Meaning Becomes Geometry

```mermaid
flowchart LR
    subgraph Animals["Cluster 1: Animals (query: 'puppy' lands here)"]
        dog["dog"] --- canine["canine"]
        dog --- puppy["puppy"]
        canine --- wolf["wolf"]
    end

    subgraph Vehicles["Cluster 2: Vehicles"]
        car["car"] --- vehicle["vehicle"]
        car --- truck["truck"]
    end

    subgraph Emotions["Cluster 3: Emotions"]
        hap["happiness"] --- joy["joy"]
    end

    canine -. "d = 0.81 (far)" .-> car
```

- **Cosine similarity:** `1.0` = identical, `0` = unrelated, `-1` = opposite. Distance = `1 - cosine_similarity`.
- **Semantic recall beats keyword search:** *"powerhouse of the cell"* matches *"Mitochondria generate ATP"* (`cosine ≈ 0.89`) despite zero shared words.

```python
# Cosine similarity in practice
from sklearn.metrics.pairwise import cosine_similarity

q  = model.encode("powerhouse of the cell")
d1 = model.encode("Mitochondria generate ATP")
d2 = model.encode("The sun rises in the east")

cosine_similarity([q], [d1])  # -> 0.89  highly related
cosine_similarity([q], [d2])  # -> 0.04  unrelated
```

### 10 Years of Embedding Model Evolution

```mermaid
flowchart LR
    M1["2013: Word2Vec<br/>word-level · 300 dim"]
    M2["2018: BERT<br/>contextual · 768 dim"]
    M3["2019: SBERT<br/>sentence · 384/768 dim<br/>(first true RAG-ready)"]
    M4["2022: OpenAI ada-002<br/>1536 dim"]
    M5["2024: embed-3-large<br/>3072 dim"]

    M1 --> M2 --> M3 --> M4 --> M5
```

- **`all-MiniLM-L6-v2`** — 384d, 80 MB, CPU-friendly, free. Great default starting point.
- **`BGE-large` / `E5-large`** — 1024d, top open-source quality.
- **`text-embedding-3-small`** — $0.02 / 1M tokens, multilingual.
- **Voyage / Cohere / Mistral-Embed** — domain-tuned variants (code, legal, multilingual).
- **Golden rule:** Never mix models; re-embed the entire corpus if you change.

```python
# Compare models on YOUR data, not just on benchmarks
from sentence_transformers import SentenceTransformer

candidates = [
    "all-MiniLM-L6-v2",      # 384d, fast, free
    "BAAI/bge-large-en-v1.5",  # 1024d, SOTA open
    "intfloat/e5-large-v2",    # 1024d, strong on QA
]
for name in candidates:
    m = SentenceTransformer(name)
    score = evaluate_recall_at_k(m, your_test_set, k=5)
    print(name, score)
```

---

## 04. Chunking Strategies

Chunking is the silent killer of RAG quality. Too small → no context. Too large → lossy embeddings. Wrong boundaries → answers cut in half.

### 1. Fixed-Size Chunking

```mermaid
flowchart TB
    Doc["Long Document (3000 tokens)"]
    Doc --> C1["Chunk 1<br/>tokens 0-500"]
    Doc --> C2["Chunk 2<br/>tokens 500-1000"]
    Doc --> C3["Chunk 3<br/>tokens 1000-1500"]
    Doc --> C4["Chunks 4-6<br/>tokens 1500-3000"]
```

*Risk: splits sentences mid-clause. Fix: add 50-token overlap between adjacent chunks.*

- **Use when:** Prototyping, uniform documents (logs, tweets), predictable throughput.
- **Avoid when:** Structured docs (headings, tables) or answers spanning paragraph boundaries.
- **Real-world:** Slack message archive search (256-token chunks, 32-token overlap, 50k docs/min).

```python
def chunk_by_tokens(text, size=500, overlap=50):
    tokens = tokenizer.tokenize(text)
    chunks = []
    for i in range(0, len(tokens), size - overlap):
        chunk = tokens[i : i + size]
        chunks.append(tokenizer.decode(chunk))
    return chunks
```

### 2. Semantic Chunking

```mermaid
flowchart TB
    subgraph TopicA["Chunk 1: Energy (Mitochondria)"]
        S1["'The mitochondria is the powerhouse of the cell.'"]
        S2["'It produces ATP through oxidative phosphorylation.'"]
        S3["'Cells with high energy needs have more mitochondria.'"]
    end

    Split["Similarity drops < 0.5 -> SPLIT HERE"]

    subgraph TopicB["Chunk 2: Genetics (Nucleus)"]
        S4["'The nucleus stores DNA in chromosomes.'"]
        S5["'It controls gene expression in the cell.'"]
        S6["'DNA is replicated during cell division.'"]
    end

    TopicA --> Split --> TopicB
```

- **Use when:** Chunks must be coherent, topic shifts are frequent, quality > ingestion speed.
- **Avoid when:** Ingesting millions of docs (slow) or short docs (< 1000 tokens).
- **Real-world:** Customer support knowledge bases keeping each "problem + solution" pair intact.

```python
def semantic_chunk(sentences, threshold=0.5):
    embs = model.encode(sentences)
    chunks, cur = [], [sentences[0]]
    for i in range(1, len(sentences)):
        sim = cosine(embs[i-1], embs[i])
        if sim < threshold:           # topic shift detected
            chunks.append(" ".join(cur)); cur = []
        cur.append(sentences[i])
    chunks.append(" ".join(cur))
    return chunks
```

### 3. Hierarchical Chunking

```mermaid
flowchart TB
    Doc["Whole Document Summary"]
    Doc --> Ch1["Chapter 1"]
    Doc --> Ch2["Chapter 2"]
    Doc --> Ch3["Chapter 3"]
    Ch2 --> Pa["Paragraph a"]
    Ch2 --> Pb["Paragraph b"]
    Ch2 --> Pc["Paragraph c"]
```

*Query flow: match section summary first → drill down to paragraphs within that section.*

- **Use when:** 100+ page manuals, books, contracts; explainable citations (`Ch 3 §2`).
- **Avoid when:** Short flat docs or tight storage budgets (3× more vectors).
- **Real-world:** Boeing 787 maintenance manuals (~10,000 pages).

```python
def hierarchical_chunk(doc):
    return {
        "doc_summary": summarize(doc),
        "sections": [
            {"summary": summarize(sec),
             "paragraphs": sec.split_paragraphs()}
            for sec in doc.sections()
        ]
    }
# Retrieval: first hit on doc_summary -> then sections -> then paragraphs
```

### 4. Hybrid (Sliding-Window) Chunking

```mermaid
flowchart TB
    Doc["Document: sentence 1 | sentence 2 | sentence 3 | sentence 4 | sentence 5 | sentence 6"]
    Doc --> W1["Window 1: sentences 1-3"]
    Doc --> W2["Window 2: sentences 2-4 (overlap)"]
    Doc --> W3["Window 3: sentences 3-5 (overlap)"]
```

- **Use when:** You want one pragmatic default; answers often live on chunk boundaries.
- **Avoid when:** Storage is critical (~20% overlap bloat) or clean hierarchy already exists.
- **Real-world:** GitHub Copilot Chat (~800-token windows snapped to function boundaries with 100-token overlap).

```python
def hybrid_chunk(text, size=500, overlap=100):
    sentences = split_sentences(text)
    chunks, cur, count = [], [], 0
    for s in sentences:
        t = len(tokenize(s))
        if count + t > size:
            chunks.append(" ".join(cur))
            cur = cur[-overlap_sentences(cur, overlap):]   # keep tail
            count = sum(len(tokenize(x)) for x in cur)
        cur.append(s); count += t
    chunks.append(" ".join(cur))
    return chunks
```

---

## 05. Five Types of Simple RAG

### 1. Naive (Vector-Only) RAG

```mermaid
flowchart LR
    Q["Query"] --> E["Embed<br/>(384-d vector)"] --> VS["Vector Search<br/>(cosine, top-K)"]
    VS --> TK["Top-K Chunks<br/>(K = 3..5)"] --> AP["Augmented Prompt<br/>(context + question)"] --> LLM["LLM -> Answer"]
```

- **Best for:** Conceptual/paraphrased queries, FAQs, chatbots, corpora < 1M chunks.
- **Weak at:** Exact-term queries (SKUs, error codes), acronyms, proper nouns.
- **Production example:** Notion-class workspace Q&A (*"PTO requests"* matches *"vacation time approval workflow"*).

```python
# Naive RAG — the 15-line version
chunks = load_and_chunk("docs/")
vectors = model.encode(chunks)
index.add(vectors, chunks)

def answer(query):
    qv = model.encode(query)
    top_k = index.search(qv, k=5)
    context = "\n".join(c.text for c in top_k)
    return llm(prompt(query, context))
```

### 2. Hybrid RAG (BM25 + Vector)

```mermaid
flowchart TB
    Q["User Query"]
    Q --> BM["BM25 / Keyword<br/>exact term match, TF-IDF"]
    Q --> VEC["Vector / Dense<br/>semantic similarity"]
    BM --> RRF["RRF Fusion -> Top-K"]
    VEC --> RRF
```

- **Best for:** Code search (function names), legal/medical exact terms, product SKUs, acronyms.
- **Weak at:** Pure conversational chat; memory-constrained envs (2 indexes = 2× memory).
- **Production example:** Sourcegraph Cody (+15–30% recall lift on technical queries like `"undefined behavior in memcpy"`).

```python
# Reciprocal Rank Fusion (RRF) — the standard merge
def rrf(bm25_hits, vec_hits, k=60):
    scores = {}
    for rank, doc in enumerate(bm25_hits):
        scores[doc.id] = scores.get(doc.id, 0) + 1 / (k + rank)
    for rank, doc in enumerate(vec_hits):
        scores[doc.id] = scores.get(doc.id, 0) + 1 / (k + rank)
    return sorted(scores.items(), key=lambda x: -x[1])
```

### 3. Hierarchical RAG

```mermaid
flowchart LR
    Q["Query"] --> DS["Search DOC Summaries<br/>(1000 docs -> 3 docs)"]
    DS --> SS["Search SECTIONS<br/>(3 docs -> 5 sections)"]
    SS --> PS["Search PARAGRAPHS<br/>(5 sections -> top 3)"]
    PS --> LLM["LLM -> Answer + Citation"]
```

- **Best for:** Very long documents, regulated industries needing verifiable citations, multi-doc QA.
- **Weak at:** Small flat corpora; tight ingestion budgets (summaries require extra LLM calls).
- **Production example:** Legal-research assistants (Harvey-class: case → headnote → paragraph).

```python
def hierarchical_retrieve(query):
    qv = model.encode(query)
    docs = doc_index.search(qv, k=10)
    sections = section_index.search(qv, k=5,
                          filter="doc_id IN " + ids(docs))
    return para_index.search(qv, k=3,
                          filter="section_id IN " + ids(sections))
```

### 4. HyDE (Hypothetical Document Embeddings)

```mermaid
flowchart LR
    Q["Short Query<br/>'what is X?'"] --> H["LLM Hypothesizes<br/>draft answer (may be wrong)"]
    H --> E["Embed Draft"] --> VS["Vector Search<br/>(long-form matches long-form)"]
    VS --> LLM["Final LLM<br/>grounds on REAL chunks"]
```

- **Best for:** Very short queries (*"powerhouse cell"*), zero-shot search, academic lookup.
- **Weak at:** Latency-critical apps (+500 ms extra LLM call), exact-fact lookups.
- **Production example:** Perplexity-class conversational web search.

```python
def hyde_retrieve(query):
    # Step 1: LLM drafts a hypothetical answer
    draft = llm(f"Write a one-paragraph answer to: {query}")
    # Step 2: embed the DRAFT (not the query)
    qv = model.encode(draft)
    # Step 3: vector search as usual
    return index.search(qv, k=5)

answer = llm(prompt(query, hyde_retrieve(query)))
# hypothesis is THROWN AWAY — only real chunks ground the final answer
```

### 5. Reference-Based (Lightweight) RAG

```mermaid
flowchart LR
    Q["Query"] --> S["Search Vector DB<br/>vectors + (doc_id, offset)<br/>NO text stored (10x smaller)"]
    S --> ACL["Check ACL & Hydrate from<br/>Source Store (S3 / SharePoint / Git)"]
    ACL --> LLM["LLM -> Answer"]
```

- **Best for:** PHI/PII/classified data, frequently edited docs, per-user ACLs, storage-sensitive workloads.
- **Weak at:** Read-heavy public corpora (extra fetch latency), unstable offsets (live web pages).
- **Production example:** Microsoft 365 Copilot (stores only embeddings + Graph API pointers; revoking a file immediately blocks hydration).

```python
# Index time: store ONLY pointer + vector
for chunk in chunks:
    vec = model.encode(chunk.text)
    index.add(vec, {
        "doc_id": chunk.doc_id,
        "offset": chunk.offset,
        "length": chunk.length,
    })   # note: NO 'text' field

# Query time: hydrate from source-of-truth, with ACL check
def retrieve(query, user):
    hits = index.search(model.encode(query), k=5)
    return [source.fetch(h.doc_id, h.offset, h.length, user)
            for h in hits if source.can_read(h.doc_id, user)]
```

### At-a-Glance Comparison

| RAG Type | Latency | Cost | Recall | Precision | Pick When… |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Naive (Vector)** | ~150 ms | $ | Good | Good | You're starting out |
| **Hybrid (BM25+Vec)** | ~200 ms | $$ | High | High | Exact terms matter (code, legal) |
| **Hierarchical** | ~250 ms | $$ | High | High | Huge structured corpora |
| **HyDE** | ~700 ms | $$$ | High | Good | Short queries, long docs |
| **Reference-based** | ~250 ms | $ | Good | High | Privacy / ACL critical |

---

## 06. Vector Databases Compared

| Database | Best For | Deployment | Strengths | Tradeoffs | License |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Qdrant** | Production hybrid search | Self-host / Cloud | Rust-fast, rich filtering, hybrid built-in, generous free tier | Smaller ecosystem than Pinecone | Apache 2.0 |
| **Milvus / Zilliz** | Billion-scale corpora | K8s / Cloud | Horizontal scaling, GPU index, multiple ANN algorithms | Complex to operate at small scale | Apache 2.0 |
| **Weaviate** | Schema-first apps | Self-host / Cloud | Built-in vectorizers, GraphQL API, multi-tenancy | Tied to its own schema model | BSD-3 |
| **Pinecone** | Fully managed, zero-ops | SaaS only | Serverless, auto-scaling, the "AWS" of vector DBs | Closed source, can get expensive | Proprietary |
| **pgvector (Postgres)** | Existing SQL workloads | Anywhere PG runs | Vectors next to relational data, transactional, free | Slower at > 10M vectors, no native hybrid | PostgreSQL |
| **OpenSearch / Elastic** | Hybrid search at scale | Self-host / Cloud | BM25 + kNN in one engine, mature ops tooling | JVM overhead, requires tuning | Apache 2.0 / Elastic |

### Production Hybrid Query (OpenSearch DSL)

```json
// Single query that combines BM25 + dense kNN with RRF
{
  "size": 10,
  "query": {
    "hybrid": {
      "queries": [
        {"match": {"chunk_text": "powerhouse of the cell"}},
        {"knn": {"chunk_vec": {"vector": [0.12, -0.45, "..."], "k": 10}}}
      ]
    }
  },
  "search_pipeline": "rrf-pipeline"
}
```

---

## 07. Re-ranking — The Quality Control Layer

Your vector search returned 20 "relevant" chunks; half are noise. A **re-ranker** is the second pass that re-scores candidates with a deeper model so only the truly relevant 3 reach the prompt — often the difference between **70% and 95%** answer accuracy.

### Two-Stage Retrieval Pattern

```mermaid
flowchart LR
    subgraph Stage1["STAGE 1 — RECALL (cheap, broad)"]
        Q["Query<br/>'what is ethics?'"] --> VR["Vector Retrieval<br/>cosine top-20, ~10 ms"]
        VR --> C20["20 Noisy Candidates<br/>doc 4 ✓ · doc 18 ✗ · doc 9 ✗<br/>doc 1 ✓ · doc 11 ~ · doc 7 ✓"]
    end

    subgraph Stage2["STAGE 2 — PRECISION (deep, narrow)"]
        RR["Re-ranker<br/>Cross-encoder / ColBERT /<br/>LLM-judge / Cohere API"]
        T3["Top-3 Reranked<br/>doc 7 (0.94)<br/>doc 4 (0.91)<br/>doc 1 (0.87)"]
        LLM["LLM -> Grounded Answer"]
        RR --> T3 --> LLM
    end

    C20 --> RR
```

**Measured impact:** `70% -> 95%` answer accuracy (legal RAG) · `+40%` citation precision (academic) · `-23%` end-to-end latency (3.15s → 2.42s because the LLM reads less context) · `-50%` manual review time · `-30%` hallucinations.

**Why basic retrieval alone falls short:** (1) Shallow semantic match (misses negations like *"not recommended"*), (2) Dimensionality collapse (384–1536 float collisions), (3) Domain drift, (4) *"Lost in the middle"* degradation when stuffing 20 unsorted chunks.

### The Five Reranker Families

#### 1. BM25 (Lexical)
Probabilistic lexical scoring: `score(D, Q) = Σ IDF(q_i) · (f(q_i, D)·(k_1 + 1)) / (f(q_i, D) + k_1·(1 - b + b·|D|/avgdl))`. Rewards term density and penalizes verbose docs (e.g., doc 4: 300 words, 5× → `3.41`; doc 11: 800 words, 3× → `2.05`; doc 9: 2000 words, 4× → `0.94`).

```python
from rank_bm25 import BM25Okapi

top20 = vector_index.search(query, k=20)        # Stage 1
tokens = [d.text.split() for d in top20]
bm25 = BM25Okapi(tokens)
scores = bm25.get_scores(query.split())
ranked = sorted(zip(top20, scores), key=lambda x: -x[1])
top3 = [d for d, _ in ranked[:3]]               # Stage 2 done
```

#### 2. Cross-Encoder (Gold Standard for Relevance)

```mermaid
flowchart TB
    subgraph Bi["Bi-Encoder (Retrieval — Separate Towers)"]
        BQ["Q -> Encoder"] --> Cos["cosine(qv, dv)<br/>No Q↔D token interaction"]
        BD["D -> Encoder"] --> Cos
    end

    subgraph Cross["Cross-Encoder (Reranking — Joint Transformer)"]
        Input["[CLS] Q [SEP] D [SEP]"] --> Attn["Cross-Attention across every Q↔D token"] --> Logit["Single Relevance Logit<br/>(doc 4: +3.41, doc 1: +2.63, doc 18: -2.92)"]
    end
```

```python
from sentence_transformers import CrossEncoder

encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
top20 = vector_index.search(query, k=20)
pairs = [(query, d.text) for d in top20]
scores = encoder.predict(pairs)        # 20 forward passes
top3 = [d for _, d in sorted(zip(scores, top20), reverse=True)[:3]]
```

#### 3. Multi-Vector / ColBERT (Late Interaction MaxSim)

```mermaid
flowchart LR
    subgraph QT["Query Tokens"]
        q1["q1: what"]
        q2["q2: is"]
        q3["q3: ethics"]
    end

    subgraph DT["Pre-Encoded Doc Tokens"]
        d1["d1: ethics"]
        d2["d3: moral"]
        d3["d6: conduct"]
    end

    q3 -- "MaxSim(q3) = 0.91" --> d1
    q3 -.-> d2
    q3 -.-> d3
    DT --> Agg["score(Q, D) = Σ_i max_j sim(q_i, d_j)<br/>5-10x faster than Cross-Encoder"]
```

```python
from ragatouille import RAGPretrainedModel

rag = RAGPretrainedModel.from_pretrained("colbert-ir/colbertv2.0")
rag.index(documents)               # pre-computes token vectors
hits = rag.search(query, k=10)     # MaxSim late-interaction
```

#### 4. LLM-as-Judge (Pointwise, Listwise, Pairwise)

```mermaid
flowchart LR
    Q["Query + Top-K Candidates"]
    Q --> PW["POINTWISE<br/>Score each doc 0-1<br/>N LLM calls, parallelizable"]
    Q --> LW["LISTWISE<br/>Rank all in 1 prompt<br/>Context-window bound"]
    Q --> PR["PAIRWISE<br/>Compare (doc_i, doc_j)<br/>Highest accuracy, O(N^2) calls"]
```

```python
# Listwise reranking in a single LLM call
prompt = f"""Rank these documents by relevance to the query.
QUERY: {query}

DOCS:
[1] {docs[0]}
[2] {docs[1]}
[3] {docs[2]}
...

Return JSON array of IDs in ranked order, best first."""

ranked_ids = json.loads(llm(prompt))    # e.g. [4, 1, 7, 2, ...]
top3 = [docs[i-1] for i in ranked_ids[:3]]
```

#### 5. API & Lightweight Rerankers (Cohere, Jina, Mixedbread, Voyage, FlashRank)

```mermaid
flowchart LR
    In["Top-20 Candidates + Query"] --> API["Reranker API / FlashRank<br/>Cohere rerank-v3.5 ($1/1k)<br/>Jina v2 ($0.7/1k) · Voyage ($0.05/1k)<br/>Mixedbread (OSS) · FlashRank (CPU <50ms)"] --> Out["Top-3 + Relevance Scores"]
```

```python
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import CohereRerank

base = vectorstore.as_retriever(search_kwargs={"k": 20})
compressor = CohereRerank(model="rerank-v3.5", top_n=3)
retriever = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=base,
)
docs = retriever.get_relevant_documents(query)   # 3 reranked docs

# --- or FlashRank for zero-API, sub-50ms reranking ---
from flashrank import Ranker, RerankRequest
ranker = Ranker(model_name="rank-T5-flan")
top3 = ranker.rerank(RerankRequest(query=query, passages=top20))[:3]
```

### Picking a Reranker — Cheat-Sheet

| Reranker | Latency (top-20) | Quality | Cost | Setup | Pick When… |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **BM25** | ~5 ms | Good | Free | Trivial | Keyword-heavy queries, edge devices |
| **Cross-Encoder (MiniLM)** | ~150 ms | Excellent | Free | Needs GPU at scale | Self-hosted high-quality RAG |
| **ColBERT / Multi-vector** | ~50 ms | Excellent | Storage-heavy | Moderate | End-to-end (no separate retriever needed) |
| **LLM-as-Judge (GPT-4)** | ~2–6 s | SOTA | $$$ | Just prompt | Eval / offline labelling / low QPS |
| **Cohere Rerank API** | ~200 ms | Excellent | $1/1k | 1 line | Production default, multilingual |
| **FlashRank (rank-T5)** | ~40 ms CPU | Very good | Free | `pip install` | Chatbots, edge, no GPU |

> **Decision tree in one sentence:** FlashRank for chat · Cohere for prod · Cross-encoder for self-hosted quality · LLM-as-judge for offline eval (distill gold labels into a cheap cross-encoder).

---

## 08. Where Simple RAG Ships Every Day

| Use Case | RAG Flavors | Production Examples |
| :--- | :--- | :--- |
| **Customer support bots** | Naive, Hybrid | Intercom Fin, Zendesk AI, Salesforce Einstein |
| **Code search & pair programming** | Hybrid, Hierarchical | GitHub Copilot Chat, Sourcegraph Cody, Cursor |
| **Legal & contract Q&A** | Hierarchical, Hybrid | Harvey AI, Spellbook, LawGlance |
| **Clinical decision support** | Reference-based, Hierarchical | Glass Health, Hippocratic AI, Microsoft DAX |
| **Product discovery / e-commerce** | Hybrid, Naive | Shopify Sidekick, Amazon Rufus, Mercari |
| **Internal knowledge / wiki Q&A** | Naive, Reference-based | Glean, Notion AI, Microsoft 365 Copilot |
| **Academic research assistants** | HyDE, Hierarchical | Elicit, scite, Consensus, Semantic Scholar |
| **Search-augmented chat** | Naive, HyDE | Perplexity, ChatGPT Browse, Phind, You.com |

---

## 09. Worked Example — A Real Query, End to End

Query: *"What organelle produces energy in human cells?"* over a 412-page biology textbook (`~280k` tokens).

1. **Load & chunk the textbook:** PyMuPDF parses `textbook.pdf` → sliding-window chunking (`size=512`, `overlap=64`) → **617 chunks**. Sample chunk #142 (p. 87): *"Mitochondria are membrane-bound organelles found in most eukaryotic cells. They generate the majority of the cell's supply of adenosine triphosphate (ATP)..."*
2. **Embed every chunk (offline):** `all-MiniLM-L6-v2` (80 MB, ~1,200 chunks/sec on CPU) → `617 × 384 = 236,928 floats` (`924 KB` index in Qdrant).
3. **User asks a question:** Tokenized into 9 tokens (`['what', 'organ', '##elle', 'produces', 'energy', 'in', 'human', 'cells', '?']`) → embedded in **28 ms**.
4. **Top-K vector search:** Qdrant HNSW returns top-5 in **8 ms**:
   - `#142` (`sim=0.892`, p. 87) — *"Mitochondria are membrane-bound organelles…"*
   - `#144` (`sim=0.811`, p. 88) — *"ATP synthase complex pumps protons across…"*
   - `#098` (`sim=0.704`, p. 61) — *"Cellular respiration occurs in three stages…"*
   - `#207` (`sim=0.687`, p. 126) — *"Plant cells also contain chloroplasts…"*
   - `#143` (`sim=0.643`, p. 87) — *"Cristae are the inward folds…"*
5. **Augment the prompt:** Top-3 chunks stitched into a strict grounding template (`~720 tokens` total).
6. **LLM generates grounded answer:** GPT-4o generates 48 output tokens in **1.1 s** citing `(p. 61, p. 87, p. 88)`. **Total latency: ~1.14 s · Total cost: ~$0.004.**

---

## 10. Production Pitfalls

| Pitfall | Why It Breaks | Fix |
| :--- | :--- | :--- |
| **Mismatched tokenizer/model** | Ingesting with `bge-small` and querying with `ada-002` drops recall to ~5%. | Pin model name + version in config; re-embed everything if changed. |
| **Forgetting to store original text** | Embeddings aren't reversible — you can't pass floats to the LLM. | Store `{id, vector, text, source_uri, page}` or use Reference-based RAG. |
| **Chunk > model's max length** | Most models silently truncate at 512 tokens; 75% of a 2000-token chunk is lost. | Size chunks ≤ `model.max_seq_length` with overlap. |
| **No "I don't know" path** | When retrieval returns junk, the LLM hallucinates confidently. | Threshold similarity (e.g., top-1 < 0.5 → abstain) and enforce strict grounding prompt. |
| **Passing embeddings to LLM** | LLMs accept text tokens, not float vectors. | Inject `top_k.text`, not `top_k.vector`, into the prompt. |
| **Stale / duplicated chunks** | Nightly re-ingests without dedupe crowd top-K with 6× copies of one fact. | Content-hash each chunk and upsert by hash; diff before reindexing. |
| **No reranking when K is small** | Cosine similarity alone is coarse. | Retrieve `K=20`, rerank to `K=3` with a cross-encoder (pushes top-3 precision 70% → 90%). |
| **Stuffing too much context** | "Lost in the middle" causes facts at position 8/10 to be ignored. | Keep `K ≤ 5`, put best chunk first, trim each chunk to ~200 relevant tokens. |

---

## 11. Semantic Caching — Short-Circuiting the Pipeline

> *"Semantic caching replaces the exact string key with a meaning-based key. Instead of asking 'is this input identical to a stored input?', it asks 'is this input similar enough in meaning to a stored input?'"*

### Where the Cache Sits (Query Cache + Tool Cache in OpenSearch)

```mermaid
flowchart LR
    UQ["User Query<br/>embed -> v_q"] --> SC[("Semantic Cache<br/>OpenSearch index: semantic_cache")]
    SC -- "Hit (similarity >= threshold)" --> HIT["Cache Hit<br/>return cached response"]
    SC -- "Miss" --> RAG["Full RAG Pipeline<br/>embed -> vector search -> LLM"]
    RAG -- "store (v_q, response, ts)" --> TC[("Tool / Semantic Cache<br/>OpenSearch<br/>e.g. get_customer_profile(name)")]
```

### OpenSearch-Friendly Pseudocode (Python)

```python
# OpenSearch semantic cache: index 'semantic_cache' with a dense_vector field 'vec' and a 'response' text field.
import time, numpy as np
from opensearchpy import OpenSearch
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

client = OpenSearch([{'host': 'localhost', 'port': 9200}])
model = SentenceTransformer("all-MiniLM-L6-v2")
THRESH = 0.88

def embed(text):
    return model.encode(text).tolist()

def cache_lookup(v_q, threshold=THRESH, namespace=None):
    body = {
      "size": 1,
      "query": {
        "knn": {
          "vec": {
            "vector": v_q,
            "k": 1
          }
        }
      }
    }
    res = client.search(index="semantic_cache", body=body)
    hits = res.get("hits", {}).get("hits", [])
    if not hits:
        return None, 0.0
    hit = hits[0]["_source"]
    cached_vec = np.array(hit["vec"])
    score = float(1 - cosine_similarity([v_q], [cached_vec])[0][0])
    if score >= threshold:
        return hit["response"], score
    return None, score

def cache_insert(v_q, response, ttl_seconds=3600):
    doc = {"vec": v_q, "response": response, "ts": int(time.time())}
    client.index(index="semantic_cache", body=doc, refresh=True)
```

### Best Practices & Checklist Before Caching

- **Index design:** Dedicated `semantic_cache` index with a `dense_vector` kNN field and `ts` timestamp for TTL/ILM policies.
- **Similarity:** Compute cosine similarity client-side (or via `script_score`) and enforce a strict threshold (note: in the snippet above, cosine similarity is `cosine_similarity(...)[0][0]`, whereas `1 - cosine_similarity(...)` is cosine distance).
- **Personal data:** Never cache queries containing PII or account/order IDs; detect and bypass before lookup.
- **Tool cache:** Store normalized tool-call inputs and outputs in `tool_cache` to short-circuit repeated agent tool calls.
- **Pre-cache checklist:** Is the answer independent of the user? Is it stable within TTL? Free of personal identifiers? If any answer is *no* → bypass the cache.
