# Postgres + pgvector

> Read alongside: the pgvector README — https://github.com/pgvector/pgvector

Postgres is the default relational database for AI apps. The **pgvector** extension
adds a `vector` column type and similarity search, turning Postgres into a vector
database — so you can store embeddings and find the "nearest" ones (semantic search / RAG).

## 1. Run Postgres + pgvector in Docker (easiest)

```powershell
# Start a Postgres 16 image that already includes pgvector:
docker run --name pgvec -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d pgvector/pgvector:pg16

# Confirm it's running:
docker ps
```

Connection details used by the demo script:
- host `localhost`, port `5432`, user `postgres`, password `postgres`, db `postgres`

## 2. Learn/refresh SQL

Open [`01_basic_sql.sql`](01_basic_sql.sql) — it covers `CREATE TABLE`, `INSERT`,
`SELECT`/`WHERE`/`ORDER BY`, `UPDATE`, `DELETE`, and a `JOIN`. Run it with any SQL
client, or via `psql`:

```powershell
docker exec -it pgvec psql -U postgres -f -  < 01_basic_sql.sql
# (or copy/paste statements into: docker exec -it pgvec psql -U postgres)
```

## 3. Vectors with pgvector (from Python)

[`02_pgvector_demo.py`](02_pgvector_demo.py) does the full loop:
1. `CREATE EXTENSION vector`
2. create a table with a `vector(4)` column
3. insert a few rows with toy embeddings
4. run a nearest-neighbor query with the `<=>` (cosine distance) operator

```powershell
# Install the client libs (already in the repo requirements.txt):
uv pip install "psycopg[binary]" pgvector numpy

python 02_pgvector_demo.py
```

## Key pgvector operators

- `<->` Euclidean (L2) distance
- `<=>` cosine distance (1 - cosine similarity) — most common for text embeddings
- `<#>` negative inner product

```sql
SELECT content
FROM documents
ORDER BY embedding <=> '[0.1, 0.2, 0.3, 0.4]'   -- closest first
LIMIT 5;
```

## Practice

- Add an index for speed on larger tables:
  `CREATE INDEX ON documents USING hnsw (embedding vector_cosine_ops);`
- Change the toy vectors and predict which row a query returns.
