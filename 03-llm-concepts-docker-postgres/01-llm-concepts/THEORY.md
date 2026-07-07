# LLM Concepts — Theory Deep Dive

> Goal: intuition an engineer needs, not researcher-level math. Read this end to
> end; it's the conceptual backbone for everything you'll build.

## 0. The one-sentence summary of an LLM

A large language model is a giant neural network trained to do one deceptively
simple thing: **predict the next token** given the tokens so far. Everything else —
answering questions, writing code, reasoning — emerges from doing that extremely
well at massive scale.

---

## 1. Tokens

### What they are
LLMs don't read characters or words — they read **tokens**, which are sub-word
chunks. Common words are often a single token; rare/long words split into several;
spaces and punctuation matter.

- Rough English rule: **1 token ≈ 4 characters ≈ ¾ of a word.**
- "Tokenization" is the reversible process of splitting text into tokens (and back).
- Different models use different tokenizers, so token counts vary by provider.

### Why you must care
- **Cost** — you're billed per token (input **and** output). Prompts and responses
  both cost money.
- **Context limits** — a model's "context window" is measured in tokens (see §6).
- **Efficiency** — code, non-English languages, and unusual characters often use
  *more* tokens per character, so they cost more and fill the window faster.

### Mental model
Think of tokens as the LLM's "atomic units of text." Every limit and price is
denominated in them.

---

## 2. Embeddings

### What they are
An **embedding** is a list of numbers (a **vector**) that represents the *meaning*
of a piece of text. The model places text in a high-dimensional space where
**semantically similar things are close together** and unrelated things are far
apart. "dog" and "puppy" land near each other; "dog" and "car" land far apart.

Real embeddings have hundreds to thousands of dimensions. Each dimension doesn't
map to a human-nameable concept — meaning is distributed across all of them.

### Measuring similarity
The standard measure is **cosine similarity** — the cosine of the angle between two
vectors:

$$\text{cosine}(\vec{a}, \vec{b}) = \frac{\vec{a} \cdot \vec{b}}{\lVert \vec{a} \rVert \, \lVert \vec{b} \rVert}$$

- `1.0` → same direction (very similar meaning)
- `0` → unrelated
- `-1` → opposite

### Why you must care
Embeddings power **semantic search** and **RAG (Retrieval-Augmented Generation)**:
1. Embed your documents once, store the vectors (in pgvector, §next module).
2. Embed the user's query.
3. Find the stored vectors with the highest cosine similarity — those are the most
   relevant documents.
4. Feed them to the LLM as context so it answers from *your* data.

This is how you make an LLM "know" your private/company documents without retraining
it.

---

## 3. Transformers & Attention

### The architecture
Modern LLMs use the **Transformer** architecture (from the 2017 paper "Attention Is
All You Need"). Its breakthrough is the **attention mechanism**.

### Attention, intuitively
When processing a word, attention lets the model **weigh how relevant every other
word is** to it, and blend in information accordingly. Classic example:

> "The animal didn't cross the street because **it** was tired."

To resolve what "it" refers to, the model's attention links "it" strongly to
"animal" (not "street"). Attention is how the model builds context-aware meaning
rather than treating words in isolation.

### Why it was revolutionary
Earlier models (RNNs) processed text sequentially and struggled with long-range
dependencies. Attention looks at **all positions at once** and directly connects
distant words, and it **parallelizes** well on GPUs — which is exactly what made
training at today's scale possible.

### How generation works
The model is trained to predict the next token. To generate text it does this
**autoregressively**: predict a token, append it, feed the whole thing back in,
predict the next, and repeat. That loop is why output arrives token by token — and
why **streaming** (SSE) is a natural fit.

You don't need the math. The takeaway: *attention = weighing relationships between
tokens; generation = predicting one token at a time in a loop.*

---

## 4. Training vs. Inference

- **Training** — the expensive, one-time-ish process of learning the model's
  **weights** (its billions of parameters) from enormous amounts of text. Costs
  huge compute; done by the model provider.
- **Inference** — *using* the trained model to generate output. This is what happens
  on **every API call you make**. Comparatively cheap per call, but it's what you
  pay for and optimize.

As an application engineer you almost always do **inference**, not training.

### Three stages of building a model like Claude/GPT
1. **Pre-training** — learn general language by predicting next tokens on a massive
   corpus. Produces a "base model" that's knowledgeable but not helpful/aligned.
2. **Fine-tuning / instruction-tuning** — further training on curated examples to
   follow instructions.
3. **RLHF (Reinforcement Learning from Human Feedback)** — humans rank model
   outputs; the model is optimized toward preferred (helpful, harmless, honest)
   responses. RLHF is *why* ChatGPT/Claude feel like cooperative assistants rather
   than raw text predictors.

### Fine-tuning (for you)
**Fine-tuning** means taking an existing model and training it a bit more on *your*
data for a specific task/style. Important nuance: for adding **knowledge**, RAG
(embeddings + retrieval) is usually cheaper and more maintainable than fine-tuning.
Fine-tuning shines for **behavior/format/style**, not for injecting facts.

---

## 5. Temperature & Sampling

At each step the model outputs a **probability distribution** over all possible next
tokens. How you pick from that distribution controls the output's character.

### Temperature
A single knob that reshapes the distribution before sampling:
- **Low (→0)** — sharpens toward the most likely token: focused, deterministic,
  repetitive. Best for facts, code, structured output.
- **High (>1)** — flattens the distribution: more variety, creativity, and risk of
  nonsense. Best for brainstorming.
- Practical ranges: **0–0.3** for factual/structured tasks, **0.7–1.0** for creative
  ones.

### Sampling strategies
- **Greedy** — always take the single highest-probability token. Deterministic but
  can be dull/repetitive.
- **Top-k** — keep only the *k* most likely tokens, renormalize, then sample.
- **Top-p (nucleus)** — keep the smallest set of tokens whose probabilities sum to
  *p* (e.g. 0.9), then sample. Adapts the candidate set to the model's confidence.

Together, temperature + top-k/top-p trade off **coherence vs. diversity**.

---

## 6. Context Window

The **context window** is the maximum number of tokens the model can consider at
once — **prompt + conversation history + output all count**. Models range from a few
thousand to hundreds of thousands (or more) of tokens.

Consequences:
- Long conversations eventually **overflow** the window; old messages must be
  dropped or **summarized**.
- Everything you stuff into the prompt (retrieved documents, system instructions,
  examples) competes for this budget.
- Bigger windows cost more and can dilute the model's focus ("lost in the middle" —
  models sometimes attend less to content buried in the middle of a very long
  context).

Managing the context window well is a core practical LLM-engineering skill.

---

## 7. Hallucination

A **hallucination** is when the model produces **confident but false** output — an
invented fact, citation, or API. It happens because the model is optimizing for
*plausible next tokens*, not truth; it has no built-in fact-checker and its training
knowledge is frozen at a cutoff date.

### Mitigations
- **Grounding / RAG** — give the model the real facts in the prompt (retrieved
  documents) so it answers from provided context, not memory.
- **Lower temperature** for factual tasks.
- **Ask for citations / "say 'I don't know'"** in the prompt.
- **Tool use** — let it call a calculator, search, or database instead of guessing.
- **Verification** — validate structured output (Pydantic/JSON Schema) and check
  claims programmatically where possible.

Hallucination can't be fully eliminated, only reduced and managed. Treating LLM
output as *needs-verification* rather than *authoritative* is the correct engineering
posture.

---

## 8. How these concepts connect (the big picture)

```
Text ──tokenize──▶ tokens ──embed──▶ vectors ──▶ Transformer (attention)
                                                        │
                                          predict next token (sampling + temperature)
                                                        │
                                              autoregressive loop ──▶ streamed output
```

- **Tokens** are the unit of everything (cost, limits).
- **Embeddings** enable retrieval (RAG) to fight **hallucination** and get around
  the frozen **training** cutoff.
- **Attention** is how meaning/context is computed.
- **Temperature/sampling** shape the generated tokens.
- The **context window** bounds how much the model can see at once.

## 9. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| "The model looks things up / knows current events." | It predicts tokens from frozen training data; it can't browse unless given tools/RAG. |
| "Bigger context window = always better." | It costs more and can dilute focus; relevant, concise context beats dumping everything. |
| "Fine-tuning is how you add knowledge." | RAG is usually better for facts; fine-tune for style/behavior. |
| "Temperature 0 guarantees identical output." | Much more deterministic, but not always bit-identical across runs/hardware. |
| "Hallucinations are rare bugs." | They're inherent; design your system to verify and ground outputs. |
| "One token = one word." | Tokens are sub-word chunks; ~¾ word on average in English. |

## 10. How to practice the theory

1. Run `01_tokens.py`: guess a paragraph's token count, then check; observe how code
   and emoji cost more tokens.
2. Run `02_embeddings.py`: predict which words are most similar before seeing the
   cosine scores.
3. Run `03_temperature_sampling.py`: watch the probability bars sharpen at low
   temperature and flatten at high temperature.
