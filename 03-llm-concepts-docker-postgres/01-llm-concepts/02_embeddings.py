"""
02_embeddings.py
================
Build intuition for embeddings and cosine similarity WITHOUT any API.

We fake tiny hand-crafted 4-dimensional "embeddings" so you can see the mechanic:
similar meanings -> vectors pointing in similar directions -> high cosine similarity.

Run it:  python 02_embeddings.py

Real embeddings have hundreds/thousands of dimensions and come from a model
(e.g. OpenAI text-embedding-3, or a local model). The MATH shown here is exactly
what a vector database (like pgvector, next folder) uses to find "nearest" text.
"""

from __future__ import annotations

import numpy as np

# Toy 4-D embeddings. Dimensions loosely mean: [animal, vehicle, small, fast]
TOY_EMBEDDINGS: dict[str, np.ndarray] = {
    "dog":    np.array([0.9, 0.0, 0.4, 0.5]),
    "puppy":  np.array([0.9, 0.0, 0.8, 0.4]),
    "cat":    np.array([0.85, 0.0, 0.6, 0.6]),
    "car":    np.array([0.0, 0.9, 0.1, 0.8]),
    "truck":  np.array([0.0, 0.95, 0.0, 0.5]),
    "rocket": np.array([0.0, 0.7, 0.0, 1.0]),
}


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """1.0 = identical direction, 0 = unrelated, -1 = opposite."""
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def most_similar(query: str, top_k: int = 3) -> list[tuple[str, float]]:
    q = TOY_EMBEDDINGS[query]
    scores = [
        (word, cosine_similarity(q, vec))
        for word, vec in TOY_EMBEDDINGS.items()
        if word != query
    ]
    scores.sort(key=lambda pair: pair[1], reverse=True)
    return scores[:top_k]


if __name__ == "__main__":
    print("=== Pairwise cosine similarity ===")
    print(f"dog  vs puppy : {cosine_similarity(TOY_EMBEDDINGS['dog'], TOY_EMBEDDINGS['puppy']):.3f}  (high: similar)")
    print(f"dog  vs car   : {cosine_similarity(TOY_EMBEDDINGS['dog'], TOY_EMBEDDINGS['car']):.3f}  (low: different)")
    print(f"car  vs truck : {cosine_similarity(TOY_EMBEDDINGS['car'], TOY_EMBEDDINGS['truck']):.3f}  (high: similar)")

    print("\n=== Nearest neighbors (semantic search!) ===")
    for query in ("dog", "rocket"):
        print(f"\nMost similar to '{query}':")
        for word, score in most_similar(query):
            print(f"  {word:8s} {score:.3f}")

    print("\n--- Takeaway ---")
    print("Semantic search = embed the query, then find stored vectors with the")
    print("highest cosine similarity. That's exactly what pgvector does at scale.")
