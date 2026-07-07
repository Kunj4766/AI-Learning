# Postgres & pgvector — Theory Deep Dive

## 1. What a relational database is

**PostgreSQL** ("Postgres") is a **relational database management system (RDBMS)**.
Data lives in **tables** made of **rows** (records) and **columns** (typed fields).
Tables can relate to one another via keys. You interact with it using **SQL**
(Structured Query Language).

Why Postgres specifically for AI apps:
- Rock-solid, open-source, mature.
- Rich type system and extensions (including **pgvector**).
- Handles both traditional relational data *and* vector search in one place, so you
  don't need a separate specialized database early on.

## 2. Core SQL you must know

SQL is **declarative** — you describe *what* you want, not *how* to get it.

- **DDL (Data Definition)** — define structure:
  - `CREATE TABLE` — define a table and its columns/types.
  - `ALTER TABLE` — change structure.
  - `DROP TABLE` — delete a table.
- **DML (Data Manipulation)** — work with rows:
  - `INSERT` — add rows.
  - `SELECT` — read rows (the workhorse).
  - `UPDATE` — modify rows.
  - `DELETE` — remove rows.

A `SELECT` has recognizable clauses:

```sql
SELECT columns
FROM table
WHERE condition          -- filter rows
ORDER BY column          -- sort
LIMIT n;                 -- cap results
```

Plus aggregation (`GROUP BY`, `COUNT`, `AVG`) and **JOIN** to combine related tables.

## 3. Keys and relationships (brief)

- **Primary key** — a column that uniquely identifies each row (often an
  auto-incrementing `id`).
- **Foreign key** — a column that references another table's primary key, creating a
  relationship (e.g. each `message` belongs to a `conversation`).
- **JOIN** — a query that stitches related rows together across tables.

These let you model structured data (users, conversations, messages) cleanly.

## 4. The new problem: searching by *meaning*

Traditional SQL search is **exact / keyword** based: `WHERE content LIKE '%dog%'`.
That finds the literal string "dog" but misses "puppy," "canine," or "my golden
retriever" — semantically related text with different words.

For AI apps you want **semantic search**: "find text that *means* something similar
to my query." That requires storing **embeddings** (the meaning-vectors from the LLM
concepts module) and finding the *nearest* vectors. Standard SQL types can't do
this. Enter pgvector.

## 5. What pgvector adds

**pgvector** is a Postgres **extension** that adds:

1. A new column type: **`vector(n)`** — stores an n-dimensional embedding.
2. **Distance operators** to measure how close two vectors are.
3. **Indexes** to make nearest-neighbor search fast at scale.

You enable it once per database:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Now Postgres *is* a vector database, alongside its normal relational features.

## 6. Storing embeddings

```sql
CREATE TABLE documents (
    id        SERIAL PRIMARY KEY,
    content   TEXT,
    embedding vector(1536)     -- dimension must match your embedding model
);
```

The dimension (`1536`, `768`, etc.) is fixed by whichever embedding model you use;
every stored vector must have that same length.

## 7. Distance operators — the heart of vector search

pgvector adds three operators; each measures "distance" (smaller = more similar):

| Operator | Distance metric | Typical use |
| --- | --- | --- |
| `<->` | Euclidean (L2) | Geometric closeness |
| `<=>` | **Cosine distance** | **Text embeddings (most common)** |
| `<#>` | Negative inner product | When vectors are normalized |

**Cosine distance** (`<=>`) is `1 - cosine_similarity`, so `0` means identical
direction (most similar). It's the default choice for text because it compares
*direction/meaning* regardless of vector magnitude.

## 8. The nearest-neighbor query (semantic search in one statement)

```sql
SELECT content
FROM documents
ORDER BY embedding <=> '[0.1, 0.2, ...]'   -- distance to the query vector
LIMIT 5;                                    -- the 5 most similar rows
```

Read it as: "sort all documents by how close their embedding is to the query
embedding, and give me the closest 5." **This single query is the core of semantic
search and RAG.** In a RAG pipeline you then feed those 5 documents to the LLM as
context.

## 9. Indexing for scale (ANN)

Comparing the query against *every* stored vector (an **exact** search) is fine for
thousands of rows but slow for millions. pgvector offers **approximate
nearest-neighbor (ANN)** indexes that trade a tiny bit of accuracy for huge speed
gains:

- **HNSW** (Hierarchical Navigable Small World) — graph-based; excellent
  speed/recall; the common default.
- **IVFFlat** — clusters vectors into lists and only searches the closest lists.

```sql
CREATE INDEX ON documents USING hnsw (embedding vector_cosine_ops);
```

Match the index's operator class (`vector_cosine_ops`) to the distance operator you
query with (`<=>`).

## 10. How this fits the RAG pipeline (the big picture)

```
Documents ──embed──▶ vectors ──store──▶ Postgres + pgvector
                                              ▲
User query ──embed──▶ query vector ──────────┘  (ORDER BY <=>)
                                              │
                              top-k similar docs ──▶ prompt ──▶ LLM ──▶ grounded answer
```

Embeddings (LLM concepts) + pgvector (storage/search) + your FastAPI service
(serving) + Docker (running Postgres) — every module converges here.

## 11. Why this matters for AI engineering

- **RAG** is the dominant pattern for giving LLMs access to private/current
  knowledge, and it's built on vector search.
- Using Postgres+pgvector means **one database** for both app data and vectors —
  simpler ops than adding a dedicated vector DB.
- Understanding distance metrics and indexing lets you tune relevance and
  performance.

## 12. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Mismatching vector dimension with the model | `vector(n)` must equal the embedding model's output size. |
| Using `LIKE`/keyword search for semantic needs | Keyword search misses meaning; use vector distance. |
| Querying with a different metric than the index | Index operator class must match the query operator (`<=>` ↔ cosine ops). |
| Skipping an index on large tables | Exact scan is slow at scale; add HNSW/IVFFlat. |
| Forgetting `CREATE EXTENSION vector` | The `vector` type/operators won't exist until the extension is enabled. |

## 13. How to practice the theory

1. Run the SQL refresher and connect each clause (`WHERE`, `ORDER BY`, `JOIN`) to the
   concepts above.
2. Run the pgvector demo, then change the query vector and predict which row comes
   back before running.
3. Add an HNSW index and re-run the query to see the same result via an ANN path.
