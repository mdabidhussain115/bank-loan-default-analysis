# Bank Loan Default / Credit Risk Analysis

**Question:** Which borrowers default, how much money is lost when they do, and
which signals should a lender use to price, approve, or watch a loan more
carefully?

This project analyses 100,000 resolved Lending Club loans with Python
(pandas) and SQL, segments default risk by credit grade, term, interest
rate, purpose, income and debt-to-income ratio, and turns the findings into
underwriting, pricing and early-warning recommendations.

## Dataset

- **Source:** Lending Club loans issued 2007–2014, public mirror hosted by
  ValidMind on Amazon S3:
  `https://vmai.s3.us-west-1.amazonaws.com/datasets/lending_club_loan_data_2007_2014.csv`
- The full file contains **466,285 loans × 79 columns**.
- Only **resolved** loans are analysed — `Fully Paid` vs
  `Charged Off` / `Default` (including the two "does not meet the credit
  policy" variants). `Current`, `Late` and `In Grace Period` loans are
  excluded because their final outcome is unknown. That leaves
  **230,795 resolved loans** with a 19.09% default rate.
- `lending-club-loans-sample.csv` in this folder is a **stratified random
  sample of exactly 100,000** of those resolved loans (random_state = 42,
  stratified on the default flag), keeping 25 analysis-relevant columns.
  The sample default rate (19.09%) matches the resolved population.
- A loan is labelled `default = 1` if its status is Charged Off / Default,
  else `0`.

## Tools

Python (pandas, matplotlib) · SQL (standard/MySQL-compatible queries) ·
Excel-ready CSV. Charts are generated in Python; no dashboard tool claim is
made for this project.

## Approach

1. **Cleaning** — parsed term ("36 months" → 36), employment length
   ("< 1 year" → 0, "10+ years" → 10, "n/a" → missing), coerced numeric
   fields, derived loan-to-income ratio.
2. **Outcome definition** — default flag from loan status (resolved loans
   only, so the default rate is not understated by still-open loans).
3. **Segmentation** — default rate by grade, term, interest-rate band,
   purpose, income band, loan-amount band, employment length, DTI band and
   past delinquencies (segments with < 200 loans excluded from rankings).
4. **Loss quantification** — defaulted principal, principal actually lost
   after repayments and recoveries, recovery rate.
5. **Risk segments & what-if** — highest-risk combination vs a low-risk
   benchmark; defaults avoided if 60-month loans defaulted at the
   36-month rate.

## Key findings (all computed from the 100,000-loan sample)

1. **Overall default rate is 19.09%** (19,094 of 100,000 loans).
   $274.4M of the $1,342.2M lent defaulted (20.44% of amount), and after
   repayments and recoveries **$191.6M of principal was lost** — only
   **30.17%** of defaulted principal was ever recovered.
2. **Credit grade is the strongest risk signal.** Default rate rises
   monotonically from **6.25% (grade A)** to **43.62% (grade G)** — grade G
   borrowers default about **7×** as often as grade A. Grades E–G are only
   11.1% of loans but produce 21.8% of defaults.
3. **Longer term, much higher risk.** 60-month loans default at **31.29%**
   vs **15.75%** for 36-month loans. If 60-month loans had defaulted at the
   36-month rate, roughly **3,347 fewer defaults** would have occurred in
   this sample alone.
4. **Price already reflects risk — but maybe not enough.** Loans priced at
   20%+ interest default at **38.82%**, vs **5.57%** for loans under 8%.
   Defaulters paid on average **16.00%** interest vs **13.28%** for
   non-defaulters, yet still generated the losses above.
5. **Purpose matters.** Small-business loans are riskiest (**30.88%**,
   n = 2,034). Debt consolidation is the biggest book (57,818 loans,
   19.88%). Wedding (12.16%) and car (12.73%) loans are safest.
6. **Affordability signals stack up.** Default rate rises from **14.13%**
   (DTI < 10) to **30.18%** (DTI 30+), and falls from **24.71%**
   (income < $30k) to **13.30%** (income $150k+). Defaulters borrowed more
   ($14,370 avg) on lower income ($65,011 avg) than non-defaulters
   ($13,198 on $73,684), with higher revolving utilisation (59.70% vs
   53.72%).
7. **Employment length barely matters** (18.29%–19.65% across all bands) —
   a useful negative result: it should carry little weight in underwriting
   compared with grade, term and DTI.
8. **Highest-risk segment:** grade E–G + 60-month term + DTI ≥ 20 is only
   **3,015 loans (3.02% of the book)** but defaults at **47.13%**, with
   $29.5M of its $63.1M lent defaulting. Contrast: grade A–B + 36-month
   loans (44,382 loans) default at **10.32%**.

## Recommendations

- **Underwriting:** tighten approval or require stronger verification for
  grade E–G applicants requesting 60-month terms, especially with
  DTI ≥ 20 (47.13% historical default). Cap loan-to-income for low-income
  applicants, where default exceeds 24%.
- **Pricing:** the 20%+ rate band still defaults at 38.82% with only ~30%
  principal recovery — check whether risk-based pricing truly covers
  expected loss (PD × LGD) at the riskiest grades, or whether exposure
  limits work better than higher rates.
- **Product design:** steer borderline borrowers to 36-month terms or
  smaller amounts; the term effect (15.75% → 31.29%) is the single biggest
  controllable lever after grade.
- **Early warning:** flag accounts with high revolving utilisation and
  past delinquencies (3+ delinquencies in 2 years → 23.36% default) for
  proactive collections contact before they roll to charge-off.
- **Purpose-based policy:** extra scrutiny / lower limits for
  small-business purpose loans (30.88% default).

## Files

| File | What it is |
|---|---|
| `lending-club-loans-sample.csv` | 100,000-loan stratified sample (25 columns + default flag) |
| `loan_default_analysis.py` | End-to-end analysis; regenerates findings + charts |
| `loan_default_queries.sql` | 10 SQL queries answering the same questions, with actual results in comments |
| `findings.json` | Machine-readable results of every computation |
| `charts/` | 6 PNG charts (grade, interest rate, purpose, term, income, DTI) |
| `project-summary.md` | Resume bullets + interview Q&A pointers |

## How to run

```bash
pip install pandas matplotlib
python3 loan_default_analysis.py   # prints findings, writes findings.json + charts/
```

## How to explain this in an interview

- **30-second pitch:** "I analysed 100,000 resolved Lending Club loans.
  19.09% defaulted and $191.6M of principal was lost after recoveries.
  Credit grade was the strongest signal — 6.25% default for grade A vs
  43.62% for grade G — followed by loan term: 60-month loans defaulted at
  double the rate of 36-month loans. I identified a small segment, grade
  E–G with 60-month terms and high DTI, that defaulted at 47%, and
  recommended tighter underwriting and term steering for it."
- **Why resolved loans only?** Including still-open loans would understate
  the default rate because their outcome isn't known yet.
- **Why a sample?** The full resolved population is 230,795 loans; a
  stratified 100,000-loan sample keeps the default rate identical (19.09%)
  and the project reproducible and shareable.
- **Connection to my fraud project:** my financial fraud detection project
  looked at transaction-level risk; this project looks at borrower-level
  credit risk. Both are about spotting loss early with data — fraud
  patterns in one, default drivers in the other.
- **Limitations to state honestly:** US peer-to-peer loans from 2007–2014,
  so rates won't match an Indian bank's book today; grade and interest
  rate are the lender's own risk outputs, so they partly encode the answer;
  this is descriptive segmentation, not a predictive model — a next step
  would be logistic regression / scorecard with train-test validation.
