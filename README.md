# AI Engineering Learning Path

A 4-week, hands-on curriculum that takes you from Python fundamentals to a fully
containerized LLM API service. Every folder contains **runnable, heavily-commented
examples** plus a `README.md` that explains the concepts and links to the best
external resources.

## How to use this repo

Each topic folder contains three things:

- **`THEORY.md`** — a detailed, plain-English explanation of the concept (read this first).
- **`README.md`** — a quick summary, how-to-run instructions, resource links, and practice tasks.
- **Example `.py` / config files** — heavily-commented, runnable code.

Recommended flow per topic:

1. Go module by module, in order. Each builds on the previous one.
2. Read the topic's **`THEORY.md`** to understand the *why*.
3. Skim the `README.md`, then run and read the example scripts.
4. Type the code yourself where you can — don't just read it.
5. Do the "Practice" tasks at the bottom of each README/THEORY.

## Setup (do this once)

Install [uv](https://astral.sh/uv) (a fast Python package manager) and Python 3.11+:

```powershell
# Windows PowerShell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Then, from this folder, create a virtual environment:
uv venv
.venv\Scripts\Activate.ps1

# Install everything used across the modules:
uv pip install -r requirements.txt
```

Get your API keys ready (used in later modules):

- Anthropic: https://console.anthropic.com
- OpenAI: https://platform.openai.com
- Groq (free tier): https://console.groq.com

Store them in a `.env` file (never commit real keys):

```
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
GROQ_API_KEY=gsk-...
```

## Curriculum map

| Folder | Original Week | Topics |
| --- | --- | --- |
| [`01-python-foundations`](01-python-foundations/) | Week 1 | Type hints, Pydantic, async/await, decorators, context managers, generators |
| [`02-web-apis-and-first-llm-call`](02-web-apis-and-first-llm-call/) | Week 2 | HTTP/REST, SSE, FastAPI, JSON Schema, auth basics |
| [`03-llm-concepts-docker-postgres`](03-llm-concepts-docker-postgres/) | Week 3 | Tokens, embeddings, transformers, sampling, Docker, Postgres + pgvector |
| [`04-capstone-llm-service`](04-capstone-llm-service/) | Week 4 | FastAPI + Anthropic + SSE streaming + retries + Docker |

## Recommended external resources (bookmark these)

- Python typing docs: https://docs.python.org/3/library/typing.html
- Pydantic docs: https://docs.pydantic.dev
- FastAPI tutorial: https://fastapi.tiangolo.com
- Real Python (decorators / context managers / generators): https://realpython.com
- The Illustrated Transformer (Jay Alammar): https://jalammar.github.io/illustrated-transformer/
- 3Blue1Brown "But what is a GPT?": https://www.youtube.com/watch?v=wjZofJX0v4M
- Simon Willison's blog: https://simonwillison.net
- Chip Huyen — AI Engineering: https://huyenchip.com
# AI-Learning
