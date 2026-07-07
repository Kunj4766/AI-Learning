# 03 · LLM Concepts + Docker + Postgres

> Original roadmap: **Week 3**

You need the *intuition* behind LLMs (not the math), plus two infrastructure
skills every AI service uses: Docker (to package and run your app) and Postgres +
pgvector (to store and search embeddings).

## What's inside

| Folder | Topic |
| --- | --- |
| [`01-llm-concepts`](01-llm-concepts/) | Tokens, embeddings, transformers/attention, training vs inference, temperature/sampling, context windows, hallucination |
| [`02-docker`](02-docker/) | Dockerfile for a FastAPI app, multi-stage builds, docker-compose |
| [`03-postgres-pgvector`](03-postgres-pgvector/) | Run Postgres in Docker, basic SQL, install pgvector, insert & query vectors |

## Suggested schedule

- **Day 1–3:** `01-llm-concepts` (read/watch the linked resources, run the demos)
- **Day 4–5:** `02-docker`
- **Day 6–7:** `03-postgres-pgvector`

## External resources

- The Illustrated Transformer (Jay Alammar): https://jalammar.github.io/illustrated-transformer/
- 3Blue1Brown "But what is a GPT?": https://www.youtube.com/watch?v=wjZofJX0v4M
- Pinecone "What are embeddings?": https://www.pinecone.io/learn/vector-embeddings/
- Anthropic docs (tokens, prompt engineering): https://docs.anthropic.com
- Simon Willison's blog: https://simonwillison.net
- Chip Huyen — AI Engineering: https://huyenchip.com
- Docker Getting Started: https://docs.docker.com/get-started/
- pgvector: https://github.com/pgvector/pgvector
