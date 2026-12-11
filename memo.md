# Halden Credit: routing complaints to the right desk

## Situation

Halden's complaint team reads each free-text complaint and sends it to one of eight desks. A
complaint sent to the wrong desk waits in a queue until someone re-routes it, while the customer's
response clock keeps running. I tested whether a router can do this step, and whether a classical
model trained on past complaints or an LLM prompted per complaint is the better choice. The data is
20,000 real CFPB complaints. It is heavily imbalanced: Credit reporting is 60.4% of complaints and
Other lending only 1.5%.

## What I built

- **Classical router:** TF-IDF (word 1-2 grams) and logistic regression on a stratified 80/20 split
  (seed 42). Three one-change tuning runs in MLflow; the winner by macro-F1 uses C = 10.
- **LLM router:** Groq `openai/gpt-oss-20b` at temperature 0, with a role, task, desk list and a
  one-desk answer format, mapped to a desk by a documented rule (0 of 40 unparseable).
- **Holding reply step:** a second prompt returns JSON with `desk`, `reply` and `needs_human`.
- **Personal eval-40:** 5 complaints per desk, so every router is scored on the same complaints.

## Results

| Router | Scored on | Accuracy | Macro-F1 | Misroutes per 1,000 |
|---|---|---|---|---|
| Classical, baseline | Held-out (4,000, natural mix) | 0.856 | 0.683 | 144 |
| Classical, tuned (C = 10) | Held-out (4,000, natural mix) | 0.869 | 0.744 | 131 |
| Classical, baseline | Eval-40 (5 per desk) | 0.500 | 0.513 | 500 |
| Classical, tuned (C = 10) | Eval-40 (5 per desk) | 0.625 | 0.623 | 375 |
| LLM | Eval-40 (5 per desk) | 0.775 | 0.768 | 225 |

**Reading the accuracy.** A router that always answers "Credit reporting" is already 60.4% accurate,
so 86.9% is about 26 points above doing nothing. I chose the tuned model by macro-F1 because accuracy
mostly measures the biggest desk: the balanced-weights run had lower accuracy (0.831) but higher
macro-F1 (0.736) than the baseline, because it caught more of the small desks.

**Business observation.** On the same 40 complaints the tuned classical router misroutes 375 per
1,000 and the LLM 225, so the LLM would send 150 fewer complaints per 1,000 into the re-route queue.
The classical router's errors pile up in one place: 9 of its 15 eval-40 misroutes went to Credit
reporting, Halden's busiest desk, so small-desk customers wait in the longest queue before anyone
notices.

**Where each router fails.** The classical router misses small desks it saw few examples of (Vehicle
loan 1 of 5, Other lending 2 of 5). The LLM misses Debt collection (1 of 5): debt complaints that
mention a credit report go to Credit reporting. On the held-out split the three most confused pairs
are Credit reporting and Debt collection (184), Cards and Credit reporting (69, mostly identity theft
with cards opened in the customer's name) and Bank and transfers and Cards (61, the same banks issue
both). Some of these are label noise: the label is the product the consumer picked when filing.

**Leakage check.** Keeping complaints with the same first 60 characters on one side of the split
barely changed the scores (tuned macro-F1 0.744 to 0.736), so repeated templates were not inflating
the first split.

**Reply step.** 40 of 40 holding replies were valid JSON with the right fields. Valid is not the same
as correct: misrouted complaints got replies naming the wrong team, and the model invents team names.

Eval-40 is small: one complaint moves accuracy by 2.5 points, so the gaps are signals, not exact
figures.

## What I would deploy

The LLM router, with the corrected prompt from the gate. It beats the tuned classical router on the
same complaints (macro-F1 0.768 against 0.623), and the people hurt by the classical router's misses
are small-desk customers whose complaints sit in the busiest queue. The LLM's failures hurt debt
collection customers, whose complaints about collector conduct get treated as report disputes.

Two numbers would change my mind:

- **Misroutes per 1,000:** if the LLM's rate on a larger natural-mix sample rose above the tuned
  classical router's 131, the classical router would win on quality as well as cost.
- **Daily volume:** the free Groq tier allows 1,000 requests and 200K tokens per day, which covers
  only a few hundred complaints. Above that, the LLM needs a paid tier, or the classical router
  (free and unlimited) should handle most complaints.

## Risks

- **Manipulation:** the LLM reads instructions inside complaint text, so a complaint could try to
  change its own desk. No guardrail is built or measured yet.
- **Data and cost:** complaint text leaves Halden for an external provider, and free tiers have daily
  limits. The classical router has neither problem.
- **Labels:** some labels follow the product the consumer chose, not the text, so part of every
  router's error is label noise.
- **Tuning bias:** the classical winner was picked on the split it is scored on, which slightly
  flatters it; a validation split would remove that bias.
- **Budget:** I used 124 LLM calls, over the Tier B cap of 100, because a full notebook rerun spent 41
  calls. Production code must not re-call the model for complaints it has already routed.

## What I would monitor

Every week: misroutes per 1,000 by desk (from re-route records), the desk mix against training, the
share of unparseable LLM answers and invalid replies, LLM calls used against the daily limit, the
share of replies flagged `needs_human`, and a hand-read sample of complaints sent to Credit reporting,
where both routers' mistakes collect.
