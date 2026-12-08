# PREVIA — From Habit to Value · من العادة إلى القيمة

**PREVIA finds the telecom revenue that sits on habit instead of value, and protects it before a competitor's offer does.**

TELETHON 2026 · Track 03 — Strengthening Customer Loyalty · Team **Tetra**

![CI](../../actions/workflows/ci.yml/badge.svg) · Python 3.11 · Streamlit · Gemini (optional) · 🧪 **All data is synthetic**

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

## Run it (3 commands)

```bash
pip install -r requirements.txt
python data/generate_data.py
streamlit run app/streamlit_app.py          # PREVIA_LLM=off for offline mode
```

Optional AI: `export GEMINI_API_KEY=...` (see `.env.example`). Without a key PREVIA uses templates automatically.

```bash
make test                     # 53 acceptance + contract tests
python -m previa              # text summary
python -m previa customer C0001
python -m previa demo-numbers # regenerates docs/DEMO_NUMBERS.md (source for the pitch)
```

## Demo path (90 seconds)

| Screen | Persona | What it shows |
|---|---|---|
| Overview | — | Revenue on habit, prepaid vs postpaid; the 2×2 with the Habit-Exposed quadrant |
| Customer Detail | **C0001** | 4 years today, recharges monthly, uses 30% more data than his bundle, never redeemed anything. Gap **76** → plan-fit advice + anniversary thank-you + 2 GB boost. **SAR 0.55, no discount** |
| Customer View | C0001 | Arabic message → choose 1 → feedback 10 → invite appears only through the gate. Recognition never depends on the invite |
| Customer Detail | **P0001** | Postpaid, always pays on time, contract ends in 2 months → **URGENT**, plan review before renewal + streaming trial. No renewal discount |
| Customer Detail | **C0003 / C0007** | Same scores, no consent → no contact. Open complaint → quality team, **no gift** |
| Pilot & ROI | — | Break-even 1.6 per 100 prepaid at 35% margin; the losing scenario is shown on purpose |

Live numbers for the pitch: [`docs/DEMO_NUMBERS.md`](docs/DEMO_NUMBERS.md) (generated, never typed by hand).

## Repository

```
previa/
├── data/
│   ├── generate_data.py      # synthetic data, seeds 42 (prepaid) · 43 (postpaid) · 44 (complaints)
│   ├── customers.csv         # 6,500 rows, data_status = SYNTHETIC
│   └── benefit_catalog.csv   # 11 items, no price cuts
├── previa/
│   ├── config.py             # EVERY weight, threshold, cost and cap, keyed by line_type
│   ├── scoring.py            # LSS, VDS, value gap, segment, drift, priority
│   ├── tags.py               # usage-derived need tags
│   ├── decision.py           # 7 ordered rules, budget, ranking → Decision records
│   ├── agent.py              # Gemini: messages + feedback tags; validation + fallback
│   ├── templates.py          # Arabic/English fallback texts
│   ├── journey.py            # choose → feedback → gated invite → opt-out
│   ├── events.py             # append-only events.csv
│   ├── roi.py                # operator ROI, break-even, payback, sample size
│   ├── service.py            # the one API the UI uses (docs/API.md)
│   └── __main__.py           # CLI
├── app/streamlit_app.py      # Operator view (4 pages) + Customer view
├── tests/                    # personas, budget, contracts, ROI, LLM guardrails, journey
└── docs/                     # ARCHITECTURE · API · DEMO_NUMBERS
```

Architecture and the production picture: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md). UI guide (Arabic): [`docs/UI_REFERENCE_AR.md`](docs/UI_REFERENCE_AR.md).

## What the tests guarantee

- The 9 demo personas (C0001–C0007, P0001–P0002) always get exactly the segment, priority, action, benefits and cost the pitch says.
- Prepaid scores do not change when postpaid rows are added.
- Budget: campaign spend ≤ SAR 2.00 × RECOGNIZE customers; no customer above SAR 10 in 12 months; at most one paid item each; MAINTAIN items ≤ SAR 0.10.
- Every decision record matches the published contract; messages fit their length limits.
- The ROI module reproduces every number in the business case (break-even 1.56 / 0.37 pp, ROI +29% / +172%, payback ≈15 / ≈8 months, 13,495 per arm).
- An invalid LLM reply is retried once, then replaced by a template; the LLM can never change a benefit; customers who must not be contacted are never sent to the LLM.
- The full journey writes the right events; an opt-out turns the customer into `NO_CONTACT`.

## Honest limits

- **Synthetic data only.** Every screen says so. No number here is a result.
- Weights and thresholds are explicit MVP defaults in `previa/config.py`, recalibrated on operator data in a pilot.
- The ROI page is illustrative: assumptions, not results. The pilot is designed to produce the proof.
- PREVIA does not predict churn, is not a points program and does not cut prices. It sits on top of the operator's CRM and loyalty program (Qitaf, Neqaty, Tamayouz-type programs).

## Privacy (PDPL)

Pseudonymous IDs only; no names, MSISDNs, national IDs or locations. Marketing needs prior opt-in consent (rule #3); "Stop these messages" on every screen; max 2 contacts per 30 days. Service recovery is a service contact with no promotion. The operator's channels send all messages; PREVIA never contacts anyone or reads contacts.

---

Team Tetra — Wed (technical), Raneem (interface), Lama and Wateen (business). MIT licence.
