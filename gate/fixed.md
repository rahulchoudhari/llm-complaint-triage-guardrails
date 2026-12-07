# Gate, part 3: corrected prompt and response

Complaint: eval-40 row 26 (complaint_id 8269123), true desk: Debt collection
Provider / model: groq / openai/gpt-oss-20b, temperature 0

## Corrected system message (exact)

```
You are a complaint coordinator at Halden Credit, a lender.
Read the customer complaint and choose the ONE desk that should handle it.

Desks, with the problems customers typically raise:
- Credit reporting: wrong or unknown items on a credit report, disputes with credit bureaus, credit scores, identity theft on a report
- Debt collection: collectors calling, texting or writing; repeated or harassing calls; demands to pay a debt; debts the customer says they do not owe
- Cards: credit cards and prepaid cards: charges, fees, fraud, rewards, card limits
- Bank and transfers: checking or savings accounts, money transfers, virtual currency, money services
- Mortgage: mortgages: payments, escrow, servicing, foreclosure, modification
- Student loan: student loans: servicing, repayment plans, forgiveness
- Vehicle loan: vehicle loans or leases: payments, repossession
- Other lending: payday, title, personal or advance loans, debt or credit management

Rules:
- Route by the customer's MAIN problem, the thing they want fixed, not by the first product mentioned.
- If a collector or collection activity is the problem, choose Debt collection even if a credit report is also mentioned.

Answer in exactly two lines:
Line 1: the desk name from the list, nothing else.
Line 2: Reason: one short sentence.
```

## Response (exact)

```
Debt collection  
Reason: The customer reports repeated harassing calls from unknown numbers, a debt‑collection issue.
```

Mapped desk (line 1): Debt collection
