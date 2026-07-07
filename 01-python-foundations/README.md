# 01 · Python Foundations That AI Work Demands

> Original roadmap: **Week 1**

Every modern AI codebase (FastAPI, Pydantic, LangChain, the OpenAI/Anthropic SDKs)
leans hard on four Python skills. Master these and the rest of the course is smooth.

## What's inside

| Folder | Topic | Why it matters for AI work |
| --- | --- | --- |
| [`01-type-hints`](01-type-hints/) | Type hints | Every AI library is fully typed; Pydantic is built on them |
| [`02-pydantic`](02-pydantic/) | Pydantic models, fields, validators | Request/response models, tool schemas, structured LLM output |
| [`03-async-await`](03-async-await/) | asyncio + aiohttp | Every LLM call is a network call; you run many concurrently |
| [`04-decorators-context-generators`](04-decorators-context-generators/) | 3 core patterns | Retry decorators, resource cleanup, streaming tokens |

## Suggested schedule

- **Day 1–2:** `01-type-hints` then `02-pydantic`
- **Day 3–4:** `03-async-await`
- **Day 5–7:** `04-decorators-context-generators`

## How to run everything

```powershell
# From the repo root, with the venv activated:
python "01-python-foundations\01-type-hints\01_basic_type_hints.py"
```

Each file is self-contained and prints output so you can see what happens.

## External resources

- Python typing basics: https://docs.python.org/3/library/typing.html
- Pydantic: https://docs.pydantic.dev
- "Python Concurrency with asyncio" (Matthew Fowler), ch. 1–4
- ArjanCodes async series (YouTube, free)
- Real Python: decorators, context managers, generators
