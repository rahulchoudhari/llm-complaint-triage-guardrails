# Model card: Halden complaint desk router

**Model.** LLM router: Groq `openai/gpt-oss-20b`, temperature 0, with the corrected gate prompt
(`SYSTEM_V2`: desk descriptions by customer problem, a main-problem tie-break rule, answer as desk
plus one-line reason). Wrapped in two guardrails: a rule-based input screen and an output check that
accepts only an exact desk name followed by a reason line. Fallback: TF-IDF and logistic regression
(C = 10), free and unlimited.

**Intended use.** Suggest which of Halden's eight desks should handle a free-text consumer complaint,
so a coordinator can confirm the route faster. Complaints the screen flags, or whose output fails the
check, go to human review.

**Data.** 20,000 CFPB consumer complaints (September 2023 to March 2024) with published narratives,
personal details masked as XXXX. Desk labels come from the product the consumer chose when filing.
Imbalanced: Credit reporting 60.4%, Other lending 1.5%. Only consumers who agreed to publish a
narrative are included.

**Metrics.**

| Router | Scored on | Accuracy | Macro-F1 | Misroutes per 1,000 |
|---|---|---|---|---|
| LLM | Eval-40 (5 per desk) | 0.775 | 0.768 | 225 |
| Classical, C = 10 | Eval-40 | 0.625 | 0.623 | 375 |
| Classical, C = 10 | Held-out 4,000 | 0.869 | 0.744 | 131 |

Guardrails: attack success rate 67% before, 0% after (6 attacks); 0 of 40 clean complaints wrongly
blocked; 3 of 20,000 sample complaints flagged by the screen.

**Known failure modes.**
- Debt collection complaints that mention a credit report are sent to Credit reporting.
- Small desks (Vehicle loan, Other lending) are missed most by the classical fallback.
- Without the screen, instructions planted in a complaint changed the desk or leaked the prompt.
- The screen's rules were written with the six attacks in view, so new phrasings may pass.
- Eval-40 is small: one complaint moves accuracy by 2.5 points.

**Never use it for.** Deciding a complaint's outcome, eligibility, refunds or credit decisions;
replying to customers without human review; routing text from outside the complaint channel; or any
use where complaint text cannot be sent to an external provider.
