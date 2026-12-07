# Halden Credit: routing complaints to the right desk

## Situation

Halden's complaint team reads each free-text complaint and sends it to one of eight desks. A
complaint sent to the wrong desk waits in a queue until someone re-routes it, while the customer's
response clock keeps running. I tested whether a router can do this step, and whether a classical
model trained on past complaints or an LLM prompted per complaint is the better choice. The data is
20,000 real CFPB complaints. It is heavily imbalanced: Credit reporting is 60.4% of complaints and
Other lending only 1.5%.

## What I built

- **Classical router:** TF-IDF (word 1-2 grams) and logistic regression, trained on a stratified
  80/20 split (seed 42), tracked in MLflow.
- **LLM router:** Groq `openai/gpt-oss-20b` at temperature 0, with a role, task, desk list and a
  one-desk answer format. Answers are mapped to a desk by a documented rule; 0 of 40 were unparseable.
- **Personal eval-40:** 5 complaints per desk, used to score both routers on the same complaints.

## Results

| Router | Scored on | Accuracy | Macro-F1 | Misroutes per 1,000 |
|---|---|---|---|---|
| Classical | Held-out split (4,000, natural mix) | 0.856 | 0.683 | 144 |
| Classical | Eval-40 (5 per desk) | 0.500 | 0.513 | 500 |
| LLM | Eval-40 (5 per desk) | 0.775 | 0.768 | 225 |

**Reading the accuracy.** A router that always answers "Credit reporting" is already 60.4%
accurate on the natural mix, so the classical model's 85.6% is about 25 points above doing nothing.
Its macro-F1 of 0.683 shows the gap: on the held-out split it finds only 10% of Other lending and 31%
of Vehicle loan complaints.

**Business observation.** On the same 40 complaints the classical router misroutes 500 per 1,000
and the LLM 225, so the LLM would put less than half as many complaints into the re-route queue. The
classical router's errors are not spread evenly: 14 of its 20 eval-40 misroutes went to Credit
reporting, Halden's busiest desk, so customers of the small desks would wait in the longest queue
before anyone notices the mistake.

**Where each router fails.** The classical router fails on small desks it saw few examples of
(Vehicle loan 1 of 5, Other lending 2 of 5). The LLM fails on Debt collection (1 of 5): 4 debt
complaints that mention a credit report were sent to Credit reporting. In both cases the people hurt
are customers of the smaller desks, whose complaints sit in the wrong queue longer.

Eval-40 is small: one complaint moves accuracy by 2.5 points, so the gap is a strong signal, not an
exact figure.

## What I would deploy

The LLM router, with the corrected prompt from the gate, which fixed the debt collection misroute it
was tested on (tested on one complaint only so far). Two numbers would change my mind:

- **Misroutes per 1,000:** if the LLM's rate on a larger natural-mix sample rose above the classical
  router's 144, the classical router would win on quality as well as cost.
- **Daily volume:** the free Groq tier allows 1,000 requests and 200K tokens per day. At several
  hundred tokens per complaint, that covers only a few hundred complaints a day. If Halden's volume is
  higher, the LLM needs a paid tier, or the classical router (free and unlimited) should handle most
  complaints.

## Risks

- **Manipulation:** the LLM reads instructions inside complaint text, so a complaint could try to
  change its own desk. I have not built or measured a guardrail yet.
- **Data and cost:** complaint text leaves Halden for an external provider, and free tiers have daily
  limits. The classical router has neither problem.
- **Labels:** some complaints labelled Debt collection read like credit report disputes, so part of
  each router's error may be label noise, not router error.
- **Repeated templates:** 5,174 complaints share their first 60 characters with another, so the
  held-out score may be inflated by near-duplicates on both sides of the split.

## What I would monitor

Every week: misroutes per 1,000 by desk (from re-route records), the desk mix against training, the
share of unparseable LLM answers, LLM calls used against the daily limit, and a hand-read sample of
complaints sent to Credit reporting, where both routers' mistakes collect.
