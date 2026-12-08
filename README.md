# PREVIA — From Habit to Value · من العادة إلى القيمة

**PREVIA finds the telecom revenue that sits on habit instead of value, and protects it before a competitor's offer does.**

TELETHON 2026 · Track 03 — Strengthening Customer Loyalty · Team **Tetra**

![CI](../../actions/workflows/ci.yml/badge.svg) · Python 3.11 · Gemini (optional) · 🧪 **All data is synthetic**

---

## The problem in one minute

- Most Saudi mobile subscribers are **prepaid**: 22.2M of stc's 28.7M human subscribers, 12.3M of Mobily's 14.4M. No contract, and often a **second SIM in the same phone** (≈17% of tracked devices on stc, 27% on Mobily, 37% on Zain).
- Loyalty programs reward **spend**, not **consistency**. Tamayouz does not count prepaid payments at all.
- Churn models act **after** usage drops.
- Nobody measures the gap between *how consistent a customer is* and *how much value the operator has given back*.

**Habit is not loyalty. It's revenue waiting for a better offer.**
Prepaid risk is **volume**. Postpaid risk is **value**: fewer leave, each is worth far more, and the contract only delays the exit.

## What PREVIA does

| Step | What | How |
|---|---|---|
| **Measure** | *Loyalty Strength* (consistency) and *Value Delivered* (benefits used, plan fit, recognition) for every prepaid and postpaid line | Percentile scores, each segment ranked only against itself |
| **Flag** | **Habit-Exposed**: LSS ≥ 70 and VDS ≤ 40 → revenue held by habit | `value_gap = LSS − VDS` |
| **Act** | Up to 3 usage-matched, cost-capped, **non-discount** options; the customer picks one | Deterministic rules + budget; open complaints go to the **quality team first** |
| **Prove** | Randomized holdout (3 arms × 25,000, 180 days) | ROI is measured, not claimed |

> **AI writes and understands. Rules decide money and consent.**
> Gemini writes the Arabic/English message and parses free-text feedback. It cannot choose, add or change a benefit. Every LLM output is schema-checked, retried once, then replaced by a template. The whole demo runs offline with `PREVIA_LLM=off`.

## What is in this repository

| Part | Where | What it is |
|---|---|---|
| **Interactive prototype (the demo)** | [`prototype/index.html`](prototype/index.html) | Single-page UI. Open it in a browser. It embeds the engine's output (`DATA`, `SNAP`), so it needs no server |
| **Backend engine** | [`previa-backend/`](previa-backend/) | Deterministic Python engine: synthetic data → scoring → decision rules → budget → JSON. Optional Gemini layer. Full documentation (Arabic): [`previa-backend/README.md`](previa-backend/README.md) |
| **Market and sources** | [`MARKET_AND_SOURCES.md`](MARKET_AND_SOURCES.md) | Every market figure, tagged source / assumption / decision |

```
previa/
├── prototype/index.html          # the demo UI (embeds the engine output)
├── previa-backend/
│   ├── previa/                   # engine: config, datagen, scoring, tags, decision, reasons,
│   │                             #         roi, advocacy, agent (Gemini), templates, events, export, cli
│   ├── tests/                    # 41 tests: personas, invariants, ROI, LLM guardrails, contracts, parity
│   ├── reference/                # executable reference spec the engine is tested against
│   ├── data/  output/            # generated: customers.csv, benefit_catalog.csv, decisions.json ...
│   └── README.md                 # backend documentation
└── .github/workflows/ci.yml      # runs the tests on every push
```

## Run the backend

```bash
cd previa-backend
pip install -r requirements.txt
python -m previa run                              # writes output/ and data/
python -m previa personas                         # the 9 demo personas
python -m previa inject ../prototype/index.html   # refresh the UI's embedded data
```

Optional AI: `export GEMINI_API_KEY=...` in your shell only, never in a file. Without a key, or with `PREVIA_LLM=off`, PREVIA uses templates automatically. Tests: `pip install -r requirements-dev.txt && python -m pytest -q`.

## The nine demo personas

| Persona | What it shows |
|---|---|
| **C0001** | 4 years, recharges monthly, uses 30% more data than his bundle, never redeemed anything. Gap **76** → plan-fit advice + anniversary thank-you + 2 GB boost. **SAR 0.55, no discount** |
| **C0002** | Loyal and already receiving value → no action |
| **C0003** | Same scores as C0001 but no consent → **no contact** |
| **C0004** | Prepaid with recharge drift → **URGENT** |
| **C0005** | Already contacted twice in 30 days → **defer** |
| **C0006** | Below the loyalty threshold → out of scope, routed to CRM |
| **C0007** | Open complaint → **quality team first, no gift** |
| **P0001** | Postpaid, always pays on time, contract ends in 2 months → **URGENT**, plan review before renewal + streaming trial. No renewal discount |
| **P0002** | Postpaid, contract not ending soon → **HIGH** |

Headline run (synthetic): 6,500 customers, 751 Habit-Exposed (11.6%), 392 recognition actions (38 urgent), 414 service-recovery cases, 301 blocked by missing consent, budget SAR 784, spent SAR 274.06.

## What the tests guarantee

- The 9 demo personas always get exactly the segment, priority, action, benefits and cost above.
- The engine reproduces the reference spec for **all 6,500 customers**, and matches the data embedded in `prototype/index.html`, so the demo and the backend cannot drift apart silently.
- Prepaid scores do not change when postpaid rows are added; contract, installments and auto-renew never enter the loyalty score.
- Budget: campaign spend ≤ SAR 2.00 × RECOGNIZE customers; no customer above SAR 10 in 12 months; at most one paid item each; MAINTAIN items are free only.
- Every decision record matches the output contract; messages fit their length limits.
- The ROI module reproduces the business-case numbers (break-even 1.56 / 0.37 per 100, ROI +29% / +172%, payback ≈15 / ≈8 months), and the losing scenario is shown honestly.
- An invalid LLM reply is retried once, then replaced by a template; the LLM can never choose or change a benefit; customers who must not be contacted are never sent to the LLM.

## Honest limits

- **Synthetic data only.** Every screen says so. No number here is a result.
- Weights and thresholds are explicit MVP defaults in `previa/config.py`, recalibrated on operator data in a pilot.
- The ROI page is illustrative: assumptions, not results. The pilot is designed to produce the proof.
- PREVIA does not predict churn, is not a points program and does not cut prices. It sits on top of the operator's CRM and loyalty program (Qitaf, Neqaty, Tamayouz-type programs).

## Privacy (PDPL)

Pseudonymous IDs only; no names, MSISDNs, national IDs or locations. Marketing needs prior opt-in consent (rule #3); "Stop these messages" on every screen; max 2 contacts per 30 days. Service recovery is a service contact with no promotion. The operator's channels send all messages; PREVIA never contacts anyone or reads contacts.

---

Team Tetra — Wed (interface), Raneem (technical), Lama and Wateen (business). MIT licence.
