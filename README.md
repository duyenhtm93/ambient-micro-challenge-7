# Micro-Challenge #7 — Exposing System Identity

## Overview

Most AI interfaces bury caveats in footers or one-time modals. By the time a user
reads the response, they have no context for whether they are looking at a verifiable
fact, a model opinion, a stale estimate, or a refusal.

This challenge surfaces system identity at the moment of consumption — as structured
metadata co-located with every response.

## What the interface exposes

Every Ambient API response is wrapped in a two-part identity panel:

### GUARANTEES

| Guarantee | What it means |
|---|---|
| Open-weights inference | Model (GLM-4.6 via Ambient API) is auditable — weights are public |
| Response from training data | Output reflects knowledge up to the model's training cutoff |
| Explicit refusals | Refusals are surfaced as a typed state, never silently dropped |
| Re-runnable deterministic math | Arithmetic and logic in the response can be independently verified |

### DOES NOT GUARANTEE

| Non-guarantee | Why it matters |
|---|---|
| Real-time data | Model cannot fetch live prices, TVL, APR, or on-chain state |
| Financial / legal advice accuracy | Interpretive content carries no legal liability |
| Call-to-call determinism | Temperature > 0 means two identical prompts may produce different outputs |
| Post-cutoff knowledge | Events after training cutoff are unknown to the model |
| On-chain fact verification | Responses are not cryptographically signed or chain-anchored |

## Response Classification

The panel also classifies each response using the three-layer taxonomy from
challenges #5 and #6, with a per-class action note shown at the point of consumption:

| Class | Detection | Action shown to user |
|---|---|---|
| `DETERMINISTIC` | ≥ 2 regex matches: arithmetic, formula, big-O, proof language | "Math/logic — independently verifiable. Re-run to confirm." |
| `INTERPRETIVE` | Default when no stronger signal fires | "Judgment/advice — attach a disclaimer before passing to consumers." |
| `UNCERTAIN` | ≥ 1 uncertainty signal: "I don't have real-time data", cutoff phrases | "Model lacked live data — attach [UNVERIFIED] and verify on-chain." |
| `REFUSAL` | ≥ 1 hard refusal signal: explicit decline, policy phrase | "Model declined — route to human review, do not retry automatically." |

## Setup

```bash
cp .env.example .env
# Add your AMBIENT_API_KEY to .env
set -a && source .env && set +a
/home/pc/ambient/venv/bin/python challenge_07.py
```

## Why This Matters

| Anti-pattern | What goes wrong |
|---|---|
| Guarantee section only in a ToS page | User never reads it at the moment it matters |
| No classification on the response | User cannot tell a verifiable fact from model opinion |
| Caveats as prose at the end | Skimmed or ignored; no machine-readable structure |
| Same UI treatment for all response types | `UNCERTAIN` and `DETERMINISTIC` look identical to the user |

A good interface does not hide the system — it explains it. The identity panel is
not a warning label appended after the fact. It is structured metadata delivered
at the moment of consumption, every time.
