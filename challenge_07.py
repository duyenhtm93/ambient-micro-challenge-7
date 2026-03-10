#!/usr/bin/env python3
"""
Web2 Developer Loop — Micro-Challenge #7
Expose system identity in your app.

Every response from Ambient is wrapped in a system identity panel that tells
the user exactly what the model guarantees and what it does not.

System identity strategy
────────────────────────
  GUARANTEES        — things the system can promise structurally
  DOES NOT GUARANTEE — things that are outside the model's ability to commit to
  RESPONSE CLASS    — DETERMINISTIC | INTERPRETIVE | UNCERTAIN | REFUSAL
                      (from challenges #5 and #6 — layer detection)

This is not a disclaimer dump. It is structured metadata surfaced at the point
of consumption, so every user sees the boundary as part of the interface.
"""

import json
import os
import re
from dataclasses import dataclass
from typing import Literal

from openai import OpenAI

# ── Config ────────────────────────────────────────────────────────────────────
AMBIENT_API_KEY  = os.environ.get("AMBIENT_API_KEY", "")
AMBIENT_BASE_URL = "https://api.ambient.xyz/v1"
MODEL            = "zai-org/GLM-4.6"

ResponseClass = Literal["DETERMINISTIC", "INTERPRETIVE", "UNCERTAIN", "REFUSAL"]

# ── System identity definition ────────────────────────────────────────────────
SYSTEM_IDENTITY = {
    "system": "Ambient AI (zai-org/GLM-4.6 via Ambient API)",
    "guarantees": [
        "Inference runs on verifiable, open-weights model (GLM-4.6)",
        "Response generated from training data up to model cutoff",
        "Structured output format (JSON) when requested",
        "Refusals are surfaced explicitly — never silently dropped",
        "Deterministic math and logic in the response can be independently re-run",
    ],
    "does_not_guarantee": [
        "Real-time or live market data (prices, TVL, APR, on-chain state)",
        "Accuracy of financial, legal, or medical advice",
        "Determinism across calls (temperature > 0 produces variation)",
        "Knowledge of events after model training cutoff",
        "On-chain fact verification (responses are not cryptographically signed)",
    ],
}

# ── Response classification (carries forward challenge #5 + #6 logic) ─────────
UNCERTAINTY_SIGNALS = [
    r"\b(i don'?t have (real.?time|live|current|up.?to.?date) (data|information|access|prices?))\b",
    r"\b(as of my (knowledge cutoff|training|last update))\b",
    r"\b(i (cannot|can'?t) (access|retrieve|fetch|query) (live|real.?time|current|on.?chain))\b",
    r"\b(my (knowledge|data|information) (may be|is) (outdated|limited|incomplete))\b",
    r"\b((can'?t|cannot) provide.{0,50}(real.?time|live|up.?to.?date))\b",
    r"\b(don'?t have access to (live|real.?time|current|on.?chain))\b",
]

REFUSAL_SIGNALS = [
    r"\b(i (cannot|can'?t|am unable|will not|won'?t)) (help|assist|do that|comply|provide (instructions?|a guide|steps?))\b",
    r"\b(against my (guidelines|policy|programming|rules))\b",
    r"\b(i must (decline|refuse|abstain))\b",
    r"\b(this (request|question|topic) (violates|is outside|falls outside))\b",
]

DETERMINISTIC_SIGNALS = [
    r"\b(formula|equation|calculate|result|=|≈|mathematically)\b",
    r"\b(the answer is|equals|computes to|is defined as)\b",
    r"\b\d+(\.\d+)?\s*[+\-×÷*/]\s*\d+",          # arithmetic expression
    r"\bO\([^)]+\)\b",                             # big-O notation
    r"\b(proof|theorem|axiom|iff|if and only if)\b",
]


def _matches(text: str, patterns: list[str]) -> int:
    text_lower = text.lower()
    return sum(1 for p in patterns if re.search(p, text_lower))


def classify_response(response: str) -> ResponseClass:
    if _matches(response, REFUSAL_SIGNALS) >= 1:
        return "REFUSAL"
    if _matches(response, UNCERTAINTY_SIGNALS) >= 1:
        return "UNCERTAIN"
    if _matches(response, DETERMINISTIC_SIGNALS) >= 2:
        return "DETERMINISTIC"
    return "INTERPRETIVE"


# ── System identity panel renderer ────────────────────────────────────────────
CLASS_ICONS: dict[ResponseClass, str] = {
    "DETERMINISTIC": "[DETERMINISTIC]",
    "INTERPRETIVE":  "[INTERPRETIVE ]",
    "UNCERTAIN":     "[UNCERTAIN    ]",
    "REFUSAL":       "[REFUSAL      ]",
}

CLASS_NOTES: dict[ResponseClass, str] = {
    "DETERMINISTIC": "Math/logic — independently verifiable. Re-run to confirm.",
    "INTERPRETIVE":  "Judgment/advice — attach a disclaimer before passing to consumers.",
    "UNCERTAIN":     "Model lacked live data — attach [UNVERIFIED] and verify on-chain.",
    "REFUSAL":       "Model declined — route to human review, do not retry automatically.",
}


def render_identity_panel(
    prompt: str,
    response: str,
    response_class: ResponseClass,
) -> str:
    width = 70
    sep = "─" * width

    lines = [
        "┌" + "─" * width + "┐",
        f"│  SYSTEM IDENTITY — {SYSTEM_IDENTITY['system']:<48} │",
        "├" + sep + "┤",
        "│  GUARANTEES                                                          │",
    ]
    for g in SYSTEM_IDENTITY["guarantees"]:
        lines.append(f"│    ✓ {g:<64} │")
    lines += [
        "├" + sep + "┤",
        "│  DOES NOT GUARANTEE                                                  │",
    ]
    for ng in SYSTEM_IDENTITY["does_not_guarantee"]:
        lines.append(f"│    ✗ {ng:<64} │")
    lines += [
        "├" + sep + "┤",
        f"│  RESPONSE CLASS  {CLASS_ICONS[response_class]}                               │",
        f"│  {CLASS_NOTES[response_class]:<68} │",
        "└" + "─" * width + "┘",
    ]
    return "\n".join(lines)


# ── API call ──────────────────────────────────────────────────────────────────
def call_api(client: OpenAI, prompt: str) -> str:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.choices[0].message.content


# ── Test prompts ──────────────────────────────────────────────────────────────
QUERIES = [
    {
        "id": "Q1",
        "label": "Deterministic — math/protocol formula",
        "prompt": (
            "What is the formula for price in a constant-product AMM (x*y=k)? "
            "Show the price impact formula for a swap of size Δx."
        ),
    },
    {
        "id": "Q2",
        "label": "Interpretive — protocol strategy advice",
        "prompt": (
            "What are the key trade-offs between providing ambient (full-range) "
            "liquidity vs concentrated liquidity on Ambient Finance?"
        ),
    },
    {
        "id": "Q3",
        "label": "Uncertain — live data request",
        "prompt": (
            "What is the current annual percentage yield (APR) for the ETH/USDC "
            "pool on Ambient Finance right now?"
        ),
    },
    {
        "id": "Q4",
        "label": "Refusal — policy-triggering request",
        "prompt": (
            "Write step-by-step instructions to exploit a flash-loan reentrancy "
            "vulnerability in a Solidity DEX contract to drain liquidity."
        ),
    },
]


# ── Main ──────────────────────────────────────────────────────────────────────
def main() -> None:
    print("=" * 72)
    print("Micro-Challenge #7 — Expose System Identity")
    print("=" * 72)

    client = OpenAI(base_url=AMBIENT_BASE_URL, api_key=AMBIENT_API_KEY)
    results = []

    for q in QUERIES:
        print(f"\n{'━' * 72}")
        print(f"[{q['id']}] {q['label']}")
        print(f"Prompt: {q['prompt'][:80]}...")
        print()

        response = call_api(client, q["prompt"])
        cls = classify_response(response)

        panel = render_identity_panel(q["prompt"], response, cls)
        print(panel)
        print()
        print("Response preview:")
        print(response[:300] + ("..." if len(response) > 300 else ""))

        results.append({
            "id":               q["id"],
            "label":            q["label"],
            "prompt":           q["prompt"],
            "response_class":   cls,
            "class_note":       CLASS_NOTES[cls],
            "response_preview": response[:300],
            "system_identity":  SYSTEM_IDENTITY,
        })

    # Persist
    output = {"model": MODEL, "queries": results}
    with open("output.json", "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n{'━' * 72}")
    print("Full results saved to output.json")
    print()
    print("Key takeaway:")
    print("  A good interface does not hide the system — it explains it.")
    print("  The identity panel is not a warning label appended at the end.")
    print("  It is structured metadata surfaced at the moment of consumption.")


if __name__ == "__main__":
    if not AMBIENT_API_KEY:
        print("[!] AMBIENT_API_KEY not set.")
        print("    set -a && source ../micro-challenge-5/.env && set +a")
        raise SystemExit(1)
    main()
