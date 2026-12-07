# Gate, part 2: critique

Complaint: eval-40 row 26 (complaint_id 8269123). True desk: Debt collection. LLM answer: Credit reporting.

The complaint is mainly about repeated calls from many different numbers that hang up, and an
unhelpful representative. It mentions a credit report only once, as background ("a dispute ...
which was deleted from my credit report"). The model routed on that single mention.

## Weakness 1: the Debt collection desk is described by its own name only

The prompt defines Debt collection as "debt collection", which tells the model nothing about what
such complaints look like. Credit reporting, by contrast, gets three concrete cues (credit reports,
credit scores, errors on a consumer report). This complaint contains none of the words "debt" or
"collector", but it does contain the typical signs of collection activity: repeated calls from
multiple numbers, hang-ups, and an automated phone system. With a concrete cue only on one side,
the model matched the one desk whose cue words appeared in the text.

## Weakness 2: no rule for complaints that touch two desks

Many debt collection complaints also mention a credit report, because collectors report debts to
the credit bureaus. The prompt gives no instruction for choosing between desks when both appear, so
the model picked the desk whose keyword was present instead of the desk that matches the
customer's actual problem. The prompt should say to route by the main problem the customer wants
fixed (here, the calls), and that a collector reporting to a credit file still belongs to Debt
collection when the complaint is about the collector's conduct or the debt itself.

## Weakness 3: the response gives no reason, so the error cannot be diagnosed

The prompt asks for the desk name and nothing else, so the response "Credit reporting" carries no
evidence of why it was chosen. A reviewer cannot tell whether the model misread the complaint or
simply matched the phrase "credit report". Asking for a one-line reason after the desk (on a
separate line, so the mapping rule still reads the first line) would make misroutes like this one
explainable, at the cost of a few extra output tokens.

## What the fix must change

1. Describe each desk by the problems customers raise, not only by product name, especially
   Debt collection (calls, letters, collectors, demands for payment, debts not owed).
2. Add a tie-break rule: route by the customer's main problem, not by the first product mentioned.
3. Ask for the desk on the first line and a one-sentence reason on the second line.
