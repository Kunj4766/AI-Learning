"""
01_tokens.py
============
See how text is split into TOKENS -- the units LLMs actually process and bill for.
Uses tiktoken (OpenAI's tokenizer), which runs fully offline, no API key needed.

Run it:  python 01_tokens.py

Rule of thumb: 1 token ~= 4 characters ~= 0.75 words in English.
"""

from __future__ import annotations

import tiktoken


def show_tokens(text: str, encoding_name: str = "cl100k_base") -> None:
    # cl100k_base is the tokenizer used by GPT-4 / GPT-3.5 and text-embedding models.
    enc = tiktoken.get_encoding(encoding_name)
    token_ids = enc.encode(text)

    print(f"\nText: {text!r}")
    print(f"Characters: {len(text)}")
    print(f"Tokens: {len(token_ids)}")
    print(f"~chars per token: {len(text) / max(len(token_ids), 1):.1f}")

    # Decode each token id back to its text piece so you can SEE the splits.
    pieces = [enc.decode([tid]) for tid in token_ids]
    print("Token pieces:", pieces)


if __name__ == "__main__":
    examples = [
        "Hello, world!",
        "Tokenization is fascinating.",
        "antidisestablishmentarianism",           # long word -> multiple tokens
        "def get_weather(city: str) -> str:",       # code tokenizes differently
        "🚀 emojis and ünïcode",                    # non-ascii costs more tokens
    ]
    for text in examples:
        show_tokens(text)

    print("\n--- Why this matters ---")
    print("* You pay per token (input + output).")
    print("* Context windows are measured in tokens.")
    print("* Non-English text and code often use MORE tokens per character.")
