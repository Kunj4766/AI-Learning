# LLM Concepts (Intuition, Not Math)

> Goal: build a working mental model. Read the linked resources, then run the demos.

## 1. Tokens

LLMs don't see words or characters — they see **tokens** (sub-word chunks). Roughly
1 token ≈ 4 characters ≈ ¾ of a word in English. You're billed per token, and
context limits are measured in tokens.

- Run [`01_tokens.py`](01_tokens.py) to split real text into tokens and count them.
- Read: Anthropic's "counting tokens" docs; try OpenAI's tiktoken playground.

## 2. Embeddings

An **embedding** turns text into a list of numbers (a vector) that captures
*meaning*. Similar meanings → nearby vectors. This powers semantic search and RAG.
"Similarity" is usually **cosine similarity** between vectors.

- Run [`02_embeddings.py`](02_embeddings.py) — a self-contained demo of vectors and
  cosine similarity (no API key needed) showing why "dog" is closer to "puppy" than to "car".
- Watch: 3Blue1Brown "But what is a GPT?"; read Pinecone's "What are embeddings?".

## 3. Transformers / Attention

The **Transformer** is the neural-network architecture behind modern LLMs.
**Attention** lets the model weigh how much each word relates to every other word
when predicting the next token ("The animal didn't cross the street because *it*
was tired" — attention links "it" to "animal").

- Read: "The Illustrated Transformer" by Jay Alammar — the single best visual explainer.

## 4. Training vs Inference, RLHF, Fine-tuning

- **Training** — the (expensive, one-time-ish) process of learning weights from huge data.
- **Inference** — using the trained model to generate output (what you do on every API call).
- **RLHF** — Reinforcement Learning from Human Feedback: aligns the model to be
  helpful/harmless using human preference data (why ChatGPT feels "assistant-like").
- **Fine-tuning** — further training a base model on your own data for a specific task.
- Read: Chip Huyen's blog / "AI Engineering" — engineer-level, not researcher-level.

## 5. Temperature, Sampling, Context Windows, Hallucination

- **Temperature** — randomness knob. `0` = deterministic/focused, higher = more
  creative/varied. Run [`03_temperature_sampling.py`](03_temperature_sampling.py) to *see* how
  temperature reshapes a probability distribution over next tokens.
- **Sampling** — how the next token is chosen from the probability distribution
  (greedy, top-k, top-p/nucleus).
- **Context window** — the max tokens (prompt + output) the model can consider at once.
- **Hallucination** — confident but false output. Mitigate with grounding/RAG,
  lower temperature, and asking the model to cite sources.
- Read: Anthropic's prompt-engineering docs; Simon Willison's blog for practical takes.

## Run the demos

```powershell
python 01_tokens.py          # uses tiktoken (offline, no API key)
python 02_embeddings.py      # pure numpy, no API key
python 03_temperature_sampling.py   # pure numpy, no API key
```

## Practice

- Paste a paragraph into `01_tokens.py` and guess the token count before running.
- In `02_embeddings.py`, add your own words and predict which are most similar.
- In `03_temperature_sampling.py`, set temperature to 0.1 vs 2.0 and compare outputs.
