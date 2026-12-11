# Halden Credit: routing complaints to the right desk

## Situation

Halden routes each free-text complaint to one of eight desks. A misrouted complaint waits in a queue
until someone re-routes it, while the customer's response clock keeps running. I compared a classical
model trained on past complaints with an LLM prompted per complaint, on 20,000 real CFPB complaints.
The data is imbalanced: Credit reporting is 60.4% of complaints, Other lending 1.5%.

## What I built

- **Classical router:** TF-IDF and logistic regression, stratified 80/20 split, tuned in MLflow
  (three one-change runs; winner by macro-F1: C = 10).
- **LLM router:** Groq `gpt-oss-20b`, temperature 0, one-desk answer mapped by a documented rule
  (0 of 40 unparseable), plus a JSON holding-reply step (40 of 40 valid).
- Both scored on my personal eval-40 (5 complaints per desk).

## Results

| Router | Scored on | Accuracy | Macro-F1 | Misroutes per 1,000 |
|---|---|---|---|---|
| Classical, tuned | Held-out 4,000 (natural mix) | 0.869 | 0.744 | 131 |
| Classical, tuned | Eval-40 | 0.625 | 0.623 | 375 |
| LLM | Eval-40 | 0.775 | 0.768 | 225 |

Always answering "Credit reporting" already scores 60.4%, so accuracy mostly measures the biggest
desk. I chose models by macro-F1: the balanced-weights run lost accuracy (0.831) but gained macro-F1
(0.736) because it caught more small-desk complaints.

**Business observation.** On the same complaints the LLM sends 150 fewer complaints per 1,000 into the
re-route queue. The classical router's misses also pile up in one place: 9 of its 15 eval-40 misroutes
went to Credit reporting, the busiest desk, so small-desk customers wait longest before anyone notices.

**Errors.** The most confused pairs are Credit reporting and Debt collection (collection accounts sit
on credit reports), Cards and Credit reporting (identity theft with cards opened in the customer's
name) and Bank and transfers and Cards (the same banks issue both). Some are label noise. Keeping
complaints with the same opening on one side of the split barely changed the scores, so templates
were not inflating them. Eval-40 is small: one complaint moves accuracy by 2.5 points.

## What I would deploy

The LLM router with the corrected gate prompt: it beats the tuned classical router on the same
complaints (macro-F1 0.768 against 0.623). Two numbers would change my mind: an LLM misroute rate
above the classical router's 131 per 1,000 on a larger natural-mix sample, or daily volume above
the free tier's 1,000 requests and 200K tokens per day (a few hundred complaints), where the free,
unlimited classical router should take most of the traffic.

## Risks

- **Who is hurt:** the classical router fails small-desk customers (Vehicle loan 1 of 5 correct); the
  LLM fails debt collection customers (1 of 5), whose complaints about collectors become report disputes.
- **Manipulation:** without guardrails, 4 of 6 planted-instruction attacks worked (two changed the
  desk, two leaked the prompt). An input screen plus an exact-desk output check cut that to 0 of 6,
  with 0 of 40 clean complaints wrongly blocked (3 of 20,000 sample complaints flagged). The cost of
  a wrong block is one complaint sent to human review, about one every five days at 1,000 a day,
  which is worth it. The rules were written with these attacks in view, so new phrasings may pass.
- **Drift:** on November-December 2025 complaints the classical router dropped from 131 to 166
  misroutes per 1,000; complaints got longer and the mix moved toward Debt collection, its weakest desk.
- **Data:** complaint text leaves Halden for an external provider.
- **Replies:** valid JSON is not a correct reply; misrouted complaints got replies naming the wrong team.
- **Budget:** I used 130 LLM calls (under the Tier A cap of 150), including 41 from an accidental
  full notebook rerun.

## What I would monitor

Weekly: misroutes per 1,000 by desk from re-route records, desk mix and median length against
training, the screen's block rate and a read of every blocked complaint, unparseable answers and
invalid replies, LLM calls against the daily limit, and a hand-read sample of complaints routed to
Credit reporting, where both routers' mistakes collect. Retrain if macro-F1 on a fresh labelled
sample falls below about 0.70.
