# Evaluation results

Answer mode: **extractive (no LLM key)**. Test questions: 18. Chunk 700/100, hybrid, top-5.

## Retrieval

| Precision@5 | Recall@5 | MRR | Hit@5 |
|---|---|---|---|
| 0.314 | 0.976 | 0.952 | 1.000 |

## Answers

| Metric | Result |
|---|---|
| Answer correctness (answerable) | 11/14 (79%) |
| Citation accuracy | 12/14 (86%) |
| Figures supported by cited text | 12/12 (100%) |
| Correct abstention (unanswerable) | 4/4 (100%) |
| Hallucination rate (unanswerable answered) | 0/4 (0%) |
| Median latency | 35 ms |

## Per question

| Question | Type | Expected | Actual (start) | Status |
|---|---|---|---|---|
| What is the FD rate for a tenure of 181 days to 364 days? | factual | 6.25% | • FinBase offers digital Fixed Deposits starting with a minimum deposit of ₹1,000 up to ₹5 | Pass |
| What TDS rate applies if I have not linked my PAN? | factual | 20% | • TDS Threshold: TDS is deducted at 10% if the total annual interest income across all dep | Pass |
| How fast will mutual fund redemption money reach me? | factual | T+1 to T+3 | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Fail |
| When will I get provisional credit for a merchant dispute? | factual | 7 working days | Eligible disputed merchant transactions receive provisional credit within 7 business days  | Pass |
| Is there any charge on UPI payments? | factual | No | There is a security cooling period restricting outward UPI payments to a maximum of ₹5,000 | Fail |
| Does the Neo card give lounge access? | factual | No | • Joining & Renewal Fee: Lifetime Free (Zero joining fee, Zero annual fee forever). • Rewa | Pass |
| How often is my credit limit reviewed for enhancement? | factual | Every 6 months | Credit limit enhancement eligibility is reviewed automatically every 6 months based on pay | Pass |
| What is the price of a physical debit card? | numerical | ₹199 + GST | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Fail |
| Which interest rate applies above ₹10,00,000 in savings? | numerical | 7.00% | • FinBase calculates interest on daily end-of-day balances, credited quarterly to the acco | Pass |
| What is the minimum salary needed for a personal loan? | numerical | ₹25,000 | Salaried applicants must have a minimum net monthly in-hand salary of ₹25,000 credited dir | Pass |
| Can I part prepay my loan without a penalty? | conditional | Up to 25% once a year after 6 EMIs | • Part-prepayment is permitted only after completing a minimum of 6 consecutive monthly EM | Pass |
| How long does it take to get the NOC after closing a loan? | factual | 3 business days | • Upon settlement of all principal, accrued interest, and foreclosure fees, an authenticat | Pass |
| What is the monthly limit on a minimum KYC account? | factual | ₹10,000 | Minimum KYC accounts have a monthly credit limit of ₹10,000 and an annual limit of ₹1,00,0 | Pass |
| How do I wake up a dormant account? | factual | In-app re-KYC and video verification | • Inactive Account: An account with no customer-initiated financial transactions for 12 co | Pass |
| Can I get a locker at a FinBase branch? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| What is the exchange rate for US dollars today? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| Does FinBase offer travel insurance? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| What is the maximum tenure for a car loan? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
