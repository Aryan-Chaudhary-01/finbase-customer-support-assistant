# Evaluation results

Answer mode: **extractive (no LLM key)**. Test questions: 38. Chunk 700/100, hybrid, top-5.

## Retrieval

| Precision@5 | Recall@5 | MRR | Hit@5 |
|---|---|---|---|
| 0.400 | 0.928 | 0.932 | 1.000 |

## Answers

| Metric | Result |
|---|---|
| Answer correctness (answerable) | 28/30 (93%) |
| Citation accuracy | 28/30 (93%) |
| Figures supported by cited text | 30/30 (100%) |
| Correct abstention (unanswerable) | 8/8 (100%) |
| Hallucination rate (unanswerable answered) | 0/8 (0%) |
| Median latency | 69 ms |

## Per question

| Question | Type | Expected | Actual (start) | Status |
|---|---|---|---|---|
| What is the minimum FD deposit? | factual | ₹1,000 | • Premature Withdrawal Permitted: Customers may break or liquidate their Fixed Deposit at  | Fail |
| What rate does a senior citizen get on a fixed deposit of 3 years to 5 years? | numerical | 7.50% p.a. | • FinBase offers digital Fixed Deposits starting with a minimum deposit of ₹1,000 up to ₹5 | Pass |
| What happens if I close my fixed deposit within 7 days of booking? | conditional | Zero interest | • Premature Withdrawal Permitted: Customers may break or liquidate their Fixed Deposit at  | Pass |
| Above what yearly interest is TDS deducted for a senior citizen? | conditional | ₹50,000 | • TDS Threshold: TDS is deducted at 10% if the total annual interest income across all dep | Pass |
| What is the lowest amount I can use to buy digital gold? | factual | ₹10 | • Purity & Storage: 24 Karat 99.9% pure digital gold backed by physical bullion stored in  | Pass |
| Can I trade Bitcoin on FinBase? | factual | No | No. FinBase explicitly does NOT offer cryptocurrency trading, Bitcoin wallets, or virtual  | Pass |
| How long does UPI auto-reversal take? | factual | T+2 business days | • Mandatory Auto-Reversal TAT: Under RBI and NPCI Harmonization of TAT guidelines, failed  | Pass |
| If a payment failed but money left my account, how soon do I get it back? | paraphrased | T+2 business days | • Mandatory Auto-Reversal TAT: Under RBI and NPCI Harmonization of TAT guidelines, failed  | Pass |
| What compensation do I get if a failed transaction refund is late? | numerical | ₹100 per day | If the auto-reversal exceeds T+2 business days, FinBase compensates you ₹100 per calendar  | Pass |
| How many outbound UPI payments can I make in 24 hours? | factual | 20 | • Standard Daily UPI Limit: Up to ₹1,00,000 per calendar day across peer-to-peer (P2P) tra | Pass |
| How many days do I have to report a wrong merchant debit? | factual | 3 calendar days | • Customers can dispute unauthorized, double, or incorrect merchant debits through the Fin | Pass |
| What does UPI response code U69 mean? | factual | NPCI / network timeout | • Protocol ID: PAY-ERR-403; Response Code: U69; System Meaning: NPCI Timeout; Customer Mes | Pass |
| What is the cashback on the Neo credit card? | factual | 1.0% on eligible retail transactions | • Joining & Renewal Fee: Lifetime Free (Zero joining fee, Zero annual fee forever). • Rewa | Pass |
| How can the Luxe card annual fee be waived? | conditional | Spend above ₹1,20,000 in a year | • Joining & Annual Fee: ₹999 + 18% GST. • Annual Fee Waiver: The annual fee for subsequent | Pass |
| What interest is charged on an unpaid credit card balance? | numerical | 3.49% per month | Finance charges are levied at 3.49% per month (effective 41.88% per annum) on the unpaid b | Pass |
| How is the minimum amount due calculated? | multi-condition | 5% of outstanding or ₹250, whichever is higher | MAD is 5% of total outstanding balance or ₹250 (whichever is greater), plus all taxes, EMI | Pass |
| What is the late payment fee if my card balance is above ₹10,000? | numerical | ₹1,000 + GST | • Fee Item: Late Payment Fee (< ₹500 balance); FinBase Neo: ₹0; FinBase Luxe: ₹0; FinBase  | Pass |
| Is the FinBase savings account zero balance? | factual | Yes, no minimum balance | • Zero Minimum Balance: The FinBase Digital Savings Account operates on a 100% zero-balanc | Pass |
| What is the savings interest rate for balances up to ₹1,00,000? | numerical | 3.50% p.a. | • FinBase calculates interest on daily end-of-day balances, credited quarterly to the acco | Pass |
| What do ATM withdrawals cost after the free limit? | numerical | ₹21 + GST | Customers receive 5 free cash withdrawals per month at partner ATMs (3 free per month at o | Pass |
| What is the daily IMPS limit? | factual | ₹5,00,000 | The daily UPI limit is ₹1,00,000 or a maximum of 20 outbound transactions per rolling 24-h | Fail |
| What is the personal loan foreclosure charge before 24 months? | conditional | 3% of outstanding principal | • The applicable foreclosure charge is 3% of the outstanding principal if the loan is clos | Pass |
| What is the personal loan processing fee? | numerical | 1.5%, min ₹1,000, max ₹15,000, plus GST | The processing fee is 1.5% of the sanctioned loan amount + 18% GST (minimum ₹1,000, maximu | Pass |
| What credit score do I need for a personal loan? | factual | 720 | A minimum bureau credit score (CIBIL or Experian) of 720 is required | Pass |
| What is the largest personal loan I can take? | factual | ₹15,00,000 | The maximum loan amount is ₹15,00,000 (15 Lakhs), subject to credit underwriting and incom | Pass |
| Which documents are accepted for KYC? | factual | Aadhaar, PAN, Passport, Driving License, Voter ID | • In accordance with RBI Master Directions on KYC, FinBase accepts the following 5 Officia | Pass |
| What do I need to keep ready for Video KYC? | multi-condition | Original PAN, white paper and pen, camera and internet, GPS on | • Operating Hours: Video KYC agents are available Monday through Saturday from 9:00 AM to  | Pass |
| When does an account become dormant? | factual | After 24 months without transactions | An account becomes Inactive after 12 continuous months of no customer transactions, and be | Pass |
| What is my liability if I report fraud after 5 days? | conditional | Capped at ₹5,000 | • Zero Liability (100% Refund): • Applies when unauthorized fraud occurs due to contributo | Pass |
| Which number should I call to report a scam on my account? | paraphrased | 1800-346-2273 | The 24/7 toll-free fraud helpline is 1800-FIN-BASE (1800-346-2273) or email fraud-alert@fi | Pass |
| Does FinBase offer a 30-year home loan? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| What is the interest rate on a car loan? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| Can I open a public provident fund account with FinBase? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| What is the price of FinBase shares today? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| Does FinBase sell health insurance policies? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| What is the weather in Delhi today? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| What are the education loan eligibility criteria? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |
| Who is the CEO of FinBase? | unanswerable | Abstain | I couldn't find information about this in the FinBase knowledge base. Please contact FinBa | Pass |

## Configuration comparison (retrieval only)

| Chunk size / overlap | Mode | Top-K | Precision@K | Recall@K | MRR | Hit@K |
|---|---|---|---|---|---|---|
| 700 / 100 | dense | 3 | 0.567 | 0.786 | 0.894 | 0.933 |
| 700 / 100 | dense | 4 | 0.450 | 0.819 | 0.894 | 0.933 |
| 700 / 100 | dense | 5 | 0.387 | 0.906 | 0.908 | 1.000 |
| 700 / 100 | bm25 | 3 | 0.589 | 0.836 | 0.911 | 0.967 |
| 700 / 100 | bm25 | 4 | 0.467 | 0.872 | 0.911 | 0.967 |
| 700 / 100 | bm25 | 5 | 0.387 | 0.900 | 0.911 | 0.967 |
| 700 / 100 | hybrid | 3 | 0.567 | 0.797 | 0.917 | 0.933 |
| 700 / 100 | hybrid | 4 | 0.475 | 0.889 | 0.925 | 0.967 |
| 700 / 100 | hybrid | 5 | 0.400 | 0.928 | 0.932 | 1.000 |
| 400 / 60 | hybrid | 4 | 0.483 | 0.885 | 0.858 | 0.967 |
| 1000 / 150 | hybrid | 4 | 0.483 | 0.917 | 0.908 | 0.967 |
