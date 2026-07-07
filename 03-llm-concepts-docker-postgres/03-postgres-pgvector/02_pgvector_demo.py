"""
02_pgvector_demo.py
===================
Full pgvector loop: enable the extension, create a table with a vector column,
insert toy embeddings, and run a nearest-neighbor (semantic search) query.

Prereqs:
    # Start Postgres+pgvector in Docker:
    docker run --name pgvec -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d pgvector/pgvector:pg16
    # Install client libs:
    uv pip install "psycopg[binary]" pgvector numpy

Run it:  python 02_pgvector_demo.py

The <=> operator is COSINE DISTANCE (0 = identical direction). We ORDER BY it to
get the most similar rows first -- the core of retrieval-augmented generation (RAG).
"""

from __future__ import annotations

import psycopg
from pgvector.psycopg import register_vector

# Connection string: postgresql://user:password@host:port/dbname
DSN = "postgresql://postgres:postgres@localhost:5432/postgres"

# Toy 4-D "embeddings" (in reality you'd get these from an embedding model).
# Dimensions loosely: [animal, vehicle, small, fast]
DOCUMENTS = [
    ("A fluffy puppy playing in the yard", [0.9, 0.0, 0.8, 0.4]),
    ("A cat napping on the sofa",           [0.85, 0.0, 0.6, 0.2]),
    ("A fast sports car on the highway",    [0.0, 0.9, 0.1, 0.9]),
    ("A rocket launching into space",       [0.0, 0.7, 0.0, 1.0]),
]

# The query "embedding" -- something dog/pet-like.
QUERY_VECTOR = [0.88, 0.0, 0.7, 0.5]


def main() -> None:
    with psycopg.connect(DSN) as conn:
        register_vector(conn)  # teaches psycopg how to send/receive `vector`
        with conn.cursor() as cur:
            # 1) Enable the extension (idempotent).
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")

            # 2) Fresh table with a 4-dimension vector column.
            cur.execute("DROP TABLE IF EXISTS documents;")
            cur.execute(
                """
                CREATE TABLE documents (
                    id        SERIAL PRIMARY KEY,
                    content   TEXT NOT NULL,
                    embedding vector(4)
                );
                """
            )

            # 3) Insert rows. Passing a Python list works thanks to register_vector.
            cur.executemany(
                "INSERT INTO documents (content, embedding) VALUES (%s, %s);",
                DOCUMENTS,
            )
            conn.commit()

            # 4) Nearest-neighbor search: order by cosine distance to the query.
            cur.execute(
                """
                SELECT content, embedding <=> %s::vector AS distance
                FROM documents
                ORDER BY distance ASC
                LIMIT 3;
                """,
                (QUERY_VECTOR,),
            )
            print("Query vector:", QUERY_VECTOR)
            print("\nMost similar documents (smaller distance = more similar):")
            for content, distance in cur.fetchall():
                print(f"  {distance:.4f}  {content}")

    print("\nTakeaway: this ORDER BY <=> query is the heart of semantic search / RAG.")


if __name__ == "__main__":
    try:
        main()
    except psycopg.OperationalError as exc:
        print("Could not connect to Postgres. Is the container running?")
        print("Start it with:")
        print("  docker run --name pgvec -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d pgvector/pgvector:pg16")
        print("\nOriginal error:", exc)
