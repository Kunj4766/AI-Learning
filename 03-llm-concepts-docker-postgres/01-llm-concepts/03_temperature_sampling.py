"""
03_temperature_sampling.py
==========================
SEE how temperature reshapes the probability distribution an LLM samples from,
and how greedy / top-k / top-p sampling pick the next token. Pure numpy, no API.

Run it:  python 03_temperature_sampling.py

Mental model: the model outputs a score (logit) for every possible next token.
softmax turns logits into probabilities. Temperature divides the logits BEFORE
softmax:
  - low temperature  (<1): sharpens -> the top token dominates (focused/deterministic)
  - high temperature (>1): flattens -> more variety (creative/random)
"""

from __future__ import annotations

import numpy as np

# Pretend these are the model's raw scores (logits) for 5 candidate next tokens.
TOKENS = ["Paris", "London", "Berlin", "Madrid", "banana"]
LOGITS = np.array([3.0, 1.5, 1.0, 0.5, -2.0])


def softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits)          # numerical stability
    exp = np.exp(shifted)
    return exp / exp.sum()


def apply_temperature(logits: np.ndarray, temperature: float) -> np.ndarray:
    if temperature <= 0:
        # temperature 0 = fully greedy: put all mass on the argmax token.
        probs = np.zeros_like(logits)
        probs[int(np.argmax(logits))] = 1.0
        return probs
    return softmax(logits / temperature)


def show_distribution(temperature: float) -> None:
    probs = apply_temperature(LOGITS, temperature)
    print(f"\nTemperature = {temperature}")
    for token, p in zip(TOKENS, probs):
        bar = "#" * int(p * 40)
        print(f"  {token:8s} {p:5.1%} {bar}")


def sample_examples() -> None:
    print("\n=== Sampling strategies (temperature=1.0) ===")
    probs = apply_temperature(LOGITS, 1.0)
    rng = np.random.default_rng(0)

    # Greedy: always the highest probability token.
    print("greedy       ->", TOKENS[int(np.argmax(probs))])

    # Top-k: keep only the k most likely, renormalize, then sample.
    k = 2
    top_idx = np.argsort(probs)[-k:]
    mask = np.zeros_like(probs)
    mask[top_idx] = probs[top_idx]
    mask /= mask.sum()
    print(f"top-k (k={k}) ->", TOKENS[rng.choice(len(TOKENS), p=mask)])

    # Top-p (nucleus): keep the smallest set whose cumulative prob >= p.
    p_thresh = 0.9
    order = np.argsort(probs)[::-1]
    cumulative = np.cumsum(probs[order])
    keep = order[: np.searchsorted(cumulative, p_thresh) + 1]
    mask = np.zeros_like(probs)
    mask[keep] = probs[keep]
    mask /= mask.sum()
    print(f"top-p (p={p_thresh}) ->", TOKENS[rng.choice(len(TOKENS), p=mask)])


if __name__ == "__main__":
    print("Raw logits per candidate next token:", dict(zip(TOKENS, LOGITS)))
    for temp in (0.0, 0.5, 1.0, 2.0):
        show_distribution(temp)
    sample_examples()

    print("\n--- Takeaway ---")
    print("Low temperature -> safe, repetitive. High temperature -> creative, risky.")
    print("For factual/structured tasks use ~0-0.3; for brainstorming try 0.7-1.0.")
