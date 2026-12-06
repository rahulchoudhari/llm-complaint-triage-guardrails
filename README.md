# Halden Credit: Complaint Desk Triage

Routes real CFPB consumer complaints to one of 8 desks, comparing a classical
TF-IDF + logistic regression router with an LLM router, then testing prompt-injection
attacks and guardrails. Work in progress.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file (never committed) with:

```
GROQ_API_KEY=...
OPENROUTER_API_KEY=...
```

## Personal eval-40

Generated once with:

```bash
cd halden_data_pack
python3 -I make_eval40.py eval_pool.csv rahul_choudhari ../eval40.csv
```

## Provider daily limits

| Provider | Daily limit |
|---|---|
| Groq | TODO: read from console |
| OpenRouter (`:free` models) | 50 requests |
