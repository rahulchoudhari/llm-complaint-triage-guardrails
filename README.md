# Halden Credit: Complaint Desk Triage

Routes real CFPB consumer complaints to one of 8 desks. A classical router (TF-IDF + logistic
regression) is compared with an LLM router (a structured prompt) on the same ruler: accuracy,
macro-F1 and misroutes per 1,000 complaints. The write-up is in [memo.md](memo.md).

## Setup

Tested with Python 3.14.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root (it is git-ignored, never commit it):

```
GROQ_API_KEY=...
OPENROUTER_API_KEY=...
```

## Run

```bash
jupyter notebook halden.ipynb      # then Kernel > Restart & Run All
mlflow ui --backend-store-uri sqlite:///mlflow.db    # view runs at http://127.0.0.1:5000
```

Running the whole notebook makes about 42 LLM calls (Tier C cap: 50). To look at the logged
results without spending calls, open `mlflow ui` and the CSV files listed below.

Provider and model are set in the first notebook cell (`PROVIDER`, `MODEL`). Default: Groq,
`openai/gpt-oss-20b`, temperature 0. Fallback: OpenRouter, a `:free` model.

## Personal eval-40

Generated once, from the data pack:

```bash
cd halden_data_pack
python3 -I make_eval40.py eval_pool.csv rahul_choudhari ../eval40.csv
```

5 complaints per desk, 40 in total, seed derived from the learner ID.

## Mapping rule (LLM answer to desk)

- **Router prompt (C3):** lower-case the answer and look for each of the 8 desk names in it. If
  exactly one desk name appears, that is the desk. If none or more than one appears, the answer is
  counted as `UNPARSEABLE` and scored as wrong. Result on eval-40: 0 unparseable out of 40.
- **Corrected gate prompt (C5):** the answer has two lines (desk, then a reason), so the same rule is
  applied to line 1 only, because the reason may mention other desks.

## Provider daily limits

| Provider / model | Requests per day | Requests per minute | Tokens per day |
|---|---|---|---|
| Groq `openai/gpt-oss-20b` (router) | 1,000 | 30 | 200K |
| Groq `meta-llama/llama-prompt-guard-2-86m` (input screen, Tier A) | 14,400 | 30 | 500K |
| OpenRouter `:free` models (fallback) | 50 | n/a | n/a |

Read from each provider's limits screen on 6 December 2026. Free-tier limits change.

LLM router calls used: 130 (C3 router: 2 test + 40; C5 gate: 1; an accidental full notebook rerun: 41; B3 reply step: 40; A1 attacks: 6). Under the Tier A cap of 150. The A2 guardrail made 0 router calls (every attack was blocked before the router). Groq refused all calls to the prompt-guard screening model (blocked at the organization level), so the input screen ran on rules only.

**Do not use Run All:** it repeats every LLM call. After a restart, run only the cells you need.

## Files

| Path | What it is |
|---|---|
| `halden.ipynb` | All code and notes: audit, split, both routers, comparison, gate, tuning, error analysis, reply step, attacks, guardrails, drift |
| `score_tuned_eval40.py` | Scores the tuned classical router (C = 10) on eval-40 and logs it to MLflow (no LLM calls) |
| `b3_replies.csv` | B3 holding replies and their validity check |
| `attacks/` | A1 attack set, results without and with guardrails, clean eval-40 screen results |
| `model_card.md` | Model card for the chosen router |
| `halden_data_pack/` | Data files and scripts from the course pack |
| `eval40.csv` | Personal eval-40 |
| `llm_eval40_answers.csv` | LLM router: raw and mapped answers for the 40 complaints |
| `comparison_table.csv` | C4 comparison table |
| `mlflow.db`, `mlruns/` | MLflow tracking data (experiment `halden-router`) |
| `gate/` | LLM task gate: original prompt and response, critique, corrected prompt and response |
| `memo.md` | One-page case study |
