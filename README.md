

# 📶 PREVIA: From Habit to Value · من العادة إلى القيمة

> "Habit is not loyalty. It's revenue waiting for a better offer."

![CI](../../actions/workflows/ci.yml/badge.svg) · Python 3.11 · Gemini (optional) · 🧪 **All data is synthetic**

### 🔗 [**Live demo: open the interactive prototype**](https://98raneemsaif-create.github.io/previa/prototype/)

TELETHON 2026 · Track 03: Strengthening Customer Loyalty · Team **Tetra** 🇸🇦

---

## 📖 Project Vision

PREVIA is an **AI decision layer for telecom operators**. It finds the revenue that stays out of habit instead of value, and protects it before a competitor's offer does.

Most Saudi mobile subscribers are prepaid: **22.2M of stc's 28.7M** human subscribers and **12.3M of Mobily's 14.4M**. They have no contract, and many already carry a second SIM: **≈17% of tracked devices on stc, 27% on Mobily and 37% on Zain**. Loyalty programs reward **spend**, not **consistency** (Tamayouz does not count prepaid payments at all), and churn models act only **after** usage drops.

Nobody measures the gap between *how consistent a customer is* and *how much value the operator has given back*. PREVIA does.

**Prepaid risk is volume. Postpaid risk is value:** fewer postpaid customers leave, but each is worth far more, and the contract only delays the exit.

📊 Every market figure and its source: [`MARKET_AND_SOURCES.md`](MARKET_AND_SOURCES.md)

---

## 🔎 Evidence

| Evidence | What it shows |
|---|---|
| Interview with an stc employee | Retention effort goes to customers already leaving; consistent long-tenure customers get little proactive investment |
| Customer pulse survey (n = 93, convenience sample) | Of **31** prepaid customers with 3+ years' tenure: **25** don't feel valued, **22** would or might switch for SAR 10 less a month |
| Published operator data | Loyalty programs (Qitaf, Tamayouz, Neqaty) earn on spend; 17–37% of devices are multi-SIM |

Directional evidence, not proof. The pilot (below) is designed to produce the proof.

---

## 🌟 Key Functionalities

* **Loyalty Strength vs Value Delivered:** two 0–100 scores per customer. Consistency (tenure, recharge or bill regularity, activity) against value received (benefits used, plan fit, recognition). Each segment is ranked only against itself.
* **Habit-Exposed detection:** consistency ≥ 70 and value ≤ 40 means revenue held by habit. The **Value Gap** (LSS − VDS) ranks them.
* **Early, transparent urgency rules:** prepaid customers whose recharge rhythm slows against their own baseline, and postpaid customers in the last 3 months of their contract, move to the top. Rules, not a churn model.
* **Seven-rule decision engine:** service complaints go to the **quality team first, with no gift**; no marketing consent means no contact (PDPL); max 2 contacts per 30 days; then up to **3 usage-matched benefits, never a price cut**.
* **Hard budget guardrails:** SAR 2.00 average per actioned customer, SAR 10 per customer per 12 months, at most one paid item.
* **AI that writes, never decides:** Gemini writes the Arabic/English message and understands free-text feedback. It cannot choose or change a benefit, sees no personal data, is schema-checked, retried once, then replaced by a ready template.
* **Customer journey:** choose one of 3 options → rate 0–10 → invite only through a gate (score ≥ 9, opted in, no invite in 90 days) → "Stop these messages" on every screen. The backend provides an append-only event log (`events.py`) for these steps.
* **Operator ROI calculator:** break-even, net value, ROI and payback for prepaid and postpaid, including the losing scenario.

> **AI writes and understands. Rules decide money and consent.**

---

## 📦 What is in this repository

| Part | Where | What it is |
|---|---|---|
| **Interactive prototype (the demo)** | [Live demo](https://98raneemsaif-create.github.io/previa/prototype/) · [`prototype/index.html`](prototype/index.html) | Single-page UI that runs in any browser with no server. It embeds the engine's output |
| **Backend engine** | [`previa-backend/`](previa-backend/) | Deterministic Python engine: synthetic data → scoring → decision rules → budget → JSON. Optional Gemini layer. 41 tests. Documentation (Arabic): [`previa-backend/README.md`](previa-backend/README.md) |
| **Market and sources** | [`MARKET_AND_SOURCES.md`](MARKET_AND_SOURCES.md) | Every market figure, tagged source / assumption / decision |

```bash
cd previa-backend
pip install -r requirements.txt
python -m previa run                              # writes output/ and data/
python -m previa personas                         # the 9 demo personas
python -m previa inject ../prototype/index.html   # refresh the prototype's embedded data
```

Offline by default: without `GEMINI_API_KEY`, or with `PREVIA_LLM=off`, every message comes from templates.

---

## 🛠️ Technical Stack

* **Language:** Python 3.11
* **Data processing:** pandas, NumPy
* **Interface:** single-page HTML/JS prototype (`prototype/index.html`) with the engine's output embedded, so it runs in any browser without a server
* **AI:** Google Gemini through `google-genai` (optional), with an offline template fallback
* **Testing:** pytest, 41 acceptance, invariant, contract, ROI and guardrail tests
* **CI:** GitHub Actions runs the tests and the engine on every push
* **Hosting:** the prototype is published with GitHub Pages

---

## 🏗️ Architecture

```
synthetic data → scoring → need tags → decision rules + budget → reasons → export (JSON) → prototype
 (6,500 rows)    LSS·VDS    from usage   7 ordered rules          codes &     decisions.json   index.html
                 Value Gap                                         guardrails  prototype_data   (DATA, SNAP)
                                                                               summary.json
                         Gemini (optional) only writes the message text, with template fallback
```

All code is in [`previa-backend/previa/`](previa-backend/previa/):

| Module | Role |
|---|---|
| `datagen.py` | Synthetic data: 5,000 prepaid (seed 42) + 1,500 postpaid (seed 43) + complaints (seed 44), plus 9 fixed demo personas |
| `config.py` | Every weight, threshold, cost, cap and the 11-item benefit catalog |
| `scoring.py` | Loyalty Strength, Value Delivered, Value Gap, segment, drift flag |
| `tags.py` | Usage-derived need tags |
| `decision.py` | Seven ordered rules, campaign budget, benefit ranking |
| `reasons.py` | Decision reason codes and guardrail labels |
| `agent.py` · `templates.py` | Optional Gemini messages and feedback tags, with validation and template fallback |
| `advocacy.py` · `events.py` | Invite gate logic and append-only event log |
| `roi.py` | Operator ROI, break-even, payback |
| `export.py` · `pipeline.py` · `cli.py` | Pipeline, JSON export, injection into the prototype, command line |

**In production (not built):** operator data warehouse → daily scoring → decision service → the operator's own campaign tool and channels. PREVIA never sends a message itself. Details: [`previa-backend/README.md`](previa-backend/README.md)

---

## 📈 Business Case

| | Prepaid | Postpaid |
|---|---|---|
| Habit-exposed customers (synthetic run) | **590** holding ≈ **SAR 323K** / year | **161** holding ≈ **SAR 291K** / year |
| Break-even (35% margin, assumption) | **1.6** extra customers kept per 100 | **0.4** per 100 |
| ROI at base case (assumption) | +29% | +172% |
| Payback (assumption) | ≈ 15 months | ≈ 8 months |

**Pricing:** paid pilot SAR 350K (6 months) · platform SAR 600K / year · SAR 1.50 per actioned customer.
**Pilot ask:** 3 arms × 25,000 prepaid customers, 180 days, measured against a holdout (13,495 per arm needed).

Assumptions, not results. Details: [`MARKET_AND_SOURCES.md`](MARKET_AND_SOURCES.md)

---

## 🧠 Challenges Overcome

* **Matching the reference exactly:** the first build differed from the team's verified reference run (603 vs 590 habit-exposed). Comparing every field against the reference data showed three different random-draw orders (the habit-weakening rows, international minutes and roaming). Fixed field by field until all 6,500 rows matched, and locked with a test.
* **Segment isolation:** postpaid was added without changing a single prepaid score, by ranking every customer only within their own line type. Tested.
* **An LLM that cannot touch money:** the model receives benefits already chosen, its reply has no field the engine reads back, customer messages that mention a discount are rejected, and customers PREVIA must not contact are never sent to it.
* **Budget that can never overshoot:** every item that costs money is checked against the remaining campaign budget, the customer's 12-month cap and the one-paid-item rule, in queue order (URGENT first).
* **Demo-day safety:** `PREVIA_LLM=off`, or no API key, runs the whole demo on templates with no internet.
* **Demo and backend cannot drift apart:** a test compares the engine's output with the data embedded in `prototype/index.html`, and `python -m previa inject` refreshes it from the engine.

---

## 🎬 Demo Personas

| ID | Story | PREVIA decides |
|---|---|---|
| **C0001** | 4 years today, recharges monthly, uses 30% more data than his bundle, never redeemed anything | Value Gap **76** → plan-fit advice + anniversary thank-you + 2 GB boost. **SAR 0.55, no discount** |
| **P0001** | Postpaid, always pays on time, contract ends in 2 months | **URGENT** → plan review before renewal + streaming trial. No renewal discount |
| **C0002** | Loyal and already receiving value | No action |
| **C0003** | Same as C0001, no marketing consent | No contact |
| **C0004** | Prepaid, recharge rhythm slowing | **URGENT** |
| **C0005** | Already contacted twice in 30 days | Defer |
| **C0006** | Below the loyalty threshold | Out of scope, routed to CRM |
| **C0007** | Same as C0001, open complaint | Quality team first, **no gift** |
| **P0002** | Postpaid, contract not ending soon | **HIGH** priority |

---

## ⚖️ Honest Limits & Privacy

* **Synthetic data only.** Every screen says so; no number here is a measured result.
* Weights are explicit MVP defaults in one config file, recalibrated on operator data in a pilot.
* PREVIA does not predict churn, is not a points program and does not cut prices. It works on top of Qitaf, Neqaty or Tamayouz-type programs.
* Pseudonymous IDs only: no names, phone numbers, national IDs or locations. Marketing needs prior opt-in consent (PDPL).

---

## 🎓 Team Tetra 🇸🇦

| Member | Role |
|---|---|
| **[Raneem Aldawsari](https://github.com/98raneemsaif-create)** | System development and AI |
| **[Lama Aldraim](https://github.com/yellowHUBcom)** | Business strategy and market research |
| **[Wateen Alanazi](https://github.com/wateenradi11-alt)** | Business model and problem validation |
| **[Wed Madkhali](https://github.com/WedMd)** | Interfaces, user experience and system |

---

## 🏛️ Acknowledgments

Built in 1.5 days at **TELETHON 2026**, Riyadh, for Track 03: Strengthening Customer Loyalty. Thanks to the stc employee who shared how retention works from the inside, and to the 93 people who answered our survey.

Developed with 💚 so that the customers who stay are the ones who feel valued. MIT licence.
