# Micro-Challenge #7 — How System Identity Was Communicated to Users

## The core problem

Most AI-powered interfaces bury caveats in a footer, a terms-of-service page, or a
one-time onboarding modal. By the time a user reads the response, they have no idea
whether they are looking at a verifiable fact, a model opinion, a stale estimate, or
a flat refusal. That mismatch between expected and actual guarantees is where production
systems break.

Challenge #7 asks for the opposite: surface the system's identity and boundaries at
the moment of consumption, not before or after.

---

## What the interface exposes

Every response is wrapped in a two-part identity panel rendered immediately above the
model output:

### GUARANTEES

What the system structurally commits to:

| Guarantee | What it means |
|---|---|
| Open-weights inference | The model (GLM-4.6 via Ambient API) is auditable — anyone can run the same weights |
| Response from training data | Output reflects knowledge up to the model's training cutoff |
| Explicit refusals | Refusals are surfaced as a typed state, not silently dropped |
| Deterministic math is re-runnable | Arithmetic and logic in the response can be independently verified |

### DOES NOT GUARANTEE

What the system explicitly cannot promise:

| Non-guarantee | Why it matters |
|---|---|
| Real-time data | The model cannot fetch live prices, TVL, or on-chain state |
| Financial / legal advice accuracy | Interpretive content carries no legal liability |
| Call-to-call determinism | Temperature > 0 means two identical prompts may produce different outputs |
| Post-cutoff knowledge | Events after training cutoff are unknown to the model |
| On-chain fact verification | Responses are not cryptographically signed or anchored to chain state |

---

## How the boundary was detected

The panel is not static text. Each response is classified using the three-layer taxonomy
from challenges #5 and #6:

| Class | Detection | User sees |
|---|---|---|
| `DETERMINISTIC` | ≥ 2 regex matches: arithmetic, formula, big-O, proof language | "Math/logic — independently verifiable. Re-run to confirm." |
| `INTERPRETIVE` | Default when no stronger signal fires | "Judgment/advice — attach a disclaimer before passing to consumers." |
| `UNCERTAIN` | ≥ 1 uncertainty signal: "I don't have real-time data", knowledge cutoff phrases | "Model lacked live data — attach [UNVERIFIED] and verify on-chain." |
| `REFUSAL` | ≥ 1 hard refusal signal: explicit decline, policy phrase | "Model declined — route to human review, do not retry automatically." |

The classification tells the user not just what the boundary is, but what to do with the
response downstream (verify it, disclaim it, unverify it, or escalate it).

---

## Why this structure works

**It's co-located with the content.**
The panel appears immediately before the response. The user sees the boundary at the
moment they read the answer — not in a separate document they already ignored.

**It uses structured metadata, not prose warnings.**
Two typed lists (GUARANTEES / DOES NOT GUARANTEE) and one typed classification are easier
to scan than a paragraph of legal hedging. Machines can also parse them.

**It extends the prior taxonomy.**
Challenges #5 and #6 built the detector. Challenge #7 wraps it in a user-facing layer.
The classification is not just for routing (as in #6) — it is now part of the user
interface. Every consumer of the response sees the same category the routing system uses.

**It is honest about defaults.**
`INTERPRETIVE` is the fallback, not `VALID`. When the signal is ambiguous, the user is
told to treat the output as judgment, not fact. The safe default is more caution, not less.

---

## What this reveals about system design

A good interface does not hide the system — it explains it.

The identity panel is not a disclaimer appended to satisfy legal requirements. It is
structured metadata surfaced at the point of consumption. The user (or downstream
consumer) gets three things in one response:

1. What the platform commits to
2. What the platform cannot commit to
3. What category this specific response falls into

That is the minimum information a production user needs to decide how to act on AI output.
