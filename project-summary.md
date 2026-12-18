# Project Summary — Bank Loan Default / Credit Risk Analysis

## Resume title

**Bank Loan Default & Credit Risk Analysis (Python, SQL)**

## Tools

Python (pandas, matplotlib) · SQL · Excel-ready CSV

## Resume bullets (all numbers computed from the actual data)

- Analysed 100,000 resolved Lending Club loans (stratified sample of 230,795
  resolved loans, 2007–2014) in Python and SQL; found a 19.09% default rate
  with $191.6M of principal lost after repayments and recoveries (only 30.17%
  of defaulted principal recovered).
- Identified credit grade as the top default driver — 6.25% for grade A vs
  43.62% for grade G — and loan term as the biggest controllable lever
  (60-month loans defaulted at 31.29% vs 15.75% for 36-month).
- Segmented default risk by interest rate, purpose, income and DTI; found
  small-business loans riskiest (30.88%), DTI 30+ borrowers defaulting at
  30.18% vs 14.13% for DTI < 10, and employment length showing almost no
  relationship with default.
- Built 6 charts and 10 SQL queries, isolated a highest-risk segment
  (grade E–G + 60-month term + DTI ≥ 20; 3.02% of loans, 47.13% default),
  and recommended tighter underwriting, term steering and early-warning
  flags for high-utilisation accounts.

## Interview Q&A pointers

1. **What was the business problem?** Lenders lose money when borrowers
   default; I measured how often that happens, how much is actually lost
   after recoveries ($191.6M of $274.4M defaulted principal in the sample),
   and which borrower/loan signals predict it.
2. **Why only resolved loans, and why a sample?** Open loans have no final
   outcome, so including them understates default. The resolved population
   was 230,795 loans; my stratified 100,000-loan sample preserves the exact
   19.09% default rate and keeps the project reproducible.
3. **Strongest finding?** Credit grade: 6.25% (A) → 43.62% (G), a 7× spread.
   But grade is the lender's own risk output, so the more actionable lever
   is term — 60-month loans default at double the 36-month rate
   (31.29% vs 15.75%).
4. **What would you recommend to the business?** Tighten grade E–G +
   60-month + high-DTI approvals (47.13% default segment), steer borderline
   borrowers to shorter terms/smaller amounts, verify that 20%+ pricing
   covers expected loss given only ~30% recovery, and early-warning flags
   on high revolving utilisation (defaulters averaged 59.70% vs 53.72%).
5. **Limitations / next steps?** US peer-to-peer data from 2007–2014, so
   absolute rates differ from an Indian bank's current book; analysis is
   descriptive segmentation, not a predictive model. Next step: logistic
   regression scorecard with train/test split and PD × LGD expected-loss
   estimation. This complements my fraud-detection project — transaction
   risk there, borrower credit risk here.
