-- Bank Loan Default / Credit Risk Analysis — SQL queries
-- Table: lending_club_loans  (load lending-club-loans-sample.csv into it;
--        the CSV already contains a 0/1 `default` flag: 1 = Charged Off /
--        Default, 0 = Fully Paid. Only resolved loans are included.)
-- Dialect: standard SQL / MySQL compatible.
-- Actual results from the 100,000-loan sample are noted under each query.

-- Q1. Overall default rate and amount at risk
SELECT COUNT(*)                                   AS loans,
       SUM(`default`)                             AS defaults,
       ROUND(AVG(`default`) * 100, 2)             AS default_rate_pct,
       SUM(loan_amnt)                             AS total_loan_amount,
       SUM(CASE WHEN `default` = 1 THEN loan_amnt ELSE 0 END)
                                                  AS defaulted_loan_amount
FROM lending_club_loans;
-- Result: 100,000 loans, 19,094 defaults, 19.09% default rate,
--         $1,342,188,275 lent, $274,380,275 defaulted (20.44% of amount).

-- Q2. Principal actually lost after repayments and recoveries
SELECT SUM(loan_amnt - total_rec_prncp - recoveries) AS principal_lost,
       ROUND(SUM(total_rec_prncp + recoveries) / SUM(loan_amnt) * 100, 2)
           AS recovery_rate_pct
FROM lending_club_loans
WHERE `default` = 1;
-- Result: $191,604,979 principal lost; only 30.17% of defaulted
--         principal was recovered through repayments + recoveries.

-- Q3. Default rate by credit grade (strongest risk signal)
SELECT grade,
       COUNT(*)                        AS loans,
       SUM(`default`)                  AS defaults,
       ROUND(AVG(`default`) * 100, 2)  AS default_rate_pct,
       ROUND(AVG(int_rate), 2)         AS avg_int_rate_pct
FROM lending_club_loans
GROUP BY grade
ORDER BY grade;
-- Result: A 6.25% (n=16,738), B 13.25%, C 21.08%, D 27.80%,
--         E 35.13%, F 41.19%, G 43.62% (n=784). Grade G defaults
--         about 7x as often as grade A.

-- Q4. Default rate by loan term
SELECT term,
       COUNT(*)                        AS loans,
       ROUND(AVG(`default`) * 100, 2)  AS default_rate_pct
FROM lending_club_loans
GROUP BY term;
-- Result: 36 months 15.75% (n=78,470) vs 60 months 31.29% (n=21,530)
--         — longer term roughly doubles the default rate.

-- Q5. Default rate by interest-rate band
SELECT CASE
           WHEN int_rate < 8  THEN '<8%'
           WHEN int_rate < 11 THEN '8-11%'
           WHEN int_rate < 14 THEN '11-14%'
           WHEN int_rate < 17 THEN '14-17%'
           WHEN int_rate < 20 THEN '17-20%'
           ELSE '20%+'
       END                             AS int_rate_band,
       COUNT(*)                        AS loans,
       ROUND(AVG(`default`) * 100, 2)  AS default_rate_pct
FROM lending_club_loans
GROUP BY int_rate_band
ORDER BY MIN(int_rate);
-- Result: <8% 5.57%, 8-11% 10.47%, 11-14% 15.59%, 14-17% 22.28%,
--         17-20% 29.35%, 20%+ 38.82%.

-- Q6. Default rate by loan purpose (min. 200 loans)
SELECT purpose,
       COUNT(*)                        AS loans,
       ROUND(AVG(`default`) * 100, 2)  AS default_rate_pct,
       SUM(CASE WHEN `default` = 1 THEN loan_amnt ELSE 0 END)
                                       AS defaulted_amount
FROM lending_club_loans
GROUP BY purpose
HAVING COUNT(*) >= 200
ORDER BY default_rate_pct DESC;
-- Result: small_business riskiest at 30.88% (n=2,034); debt_consolidation
--         is the biggest book (57,818 loans) at 19.88%; wedding 12.16%
--         and car 12.73% are safest.

-- Q7. Default rate by annual-income band
SELECT CASE
           WHEN annual_inc < 30000  THEN '<30k'
           WHEN annual_inc < 50000  THEN '30-50k'
           WHEN annual_inc < 75000  THEN '50-75k'
           WHEN annual_inc < 100000 THEN '75-100k'
           WHEN annual_inc < 150000 THEN '100-150k'
           ELSE '150k+'
       END                             AS income_band,
       COUNT(*)                        AS loans,
       ROUND(AVG(`default`) * 100, 2)  AS default_rate_pct
FROM lending_club_loans
GROUP BY income_band
ORDER BY MIN(annual_inc);
-- Result: <30k 24.71%, 30-50k 22.74%, 50-75k 19.32%, 75-100k 15.77%,
--         100-150k 13.50%, 150k+ 13.30%.

-- Q8. Default rate by debt-to-income (DTI) band
SELECT CASE
           WHEN dti < 10 THEN '<10'
           WHEN dti < 15 THEN '10-15'
           WHEN dti < 20 THEN '15-20'
           WHEN dti < 25 THEN '20-25'
           WHEN dti < 30 THEN '25-30'
           ELSE '30+'
       END                             AS dti_band,
       COUNT(*)                        AS loans,
       ROUND(AVG(`default`) * 100, 2)  AS default_rate_pct
FROM lending_club_loans
GROUP BY dti_band
ORDER BY MIN(dti);
-- Result: <10 14.13%, 10-15 16.25%, 15-20 18.99%, 20-25 22.21%,
--         25-30 26.65%, 30+ 30.18% — default risk more than doubles
--         from the lowest to the highest DTI band.

-- Q9. Defaulters vs non-defaulters profile
SELECT `default`,
       COUNT(*)                        AS loans,
       ROUND(AVG(loan_amnt))           AS avg_loan_amnt,
       ROUND(AVG(annual_inc))          AS avg_annual_inc,
       ROUND(AVG(int_rate), 2)         AS avg_int_rate_pct,
       ROUND(AVG(dti), 2)              AS avg_dti,
       ROUND(AVG(revol_util), 2)       AS avg_revol_util_pct,
       ROUND(AVG(loan_amnt / NULLIF(annual_inc, 0)), 3)
                                       AS avg_loan_to_income
FROM lending_club_loans
GROUP BY `default`;
-- Result: defaulters borrowed more ($14,370 vs $13,198) on lower income
--         ($65,011 vs $73,684), paid higher rates (16.00% vs 13.28%),
--         carried higher DTI (18.16 vs 15.93) and revolving utilisation
--         (59.70% vs 53.72%).

-- Q10. Highest-risk segment: grade E-G + 60-month term + DTI >= 20
SELECT COUNT(*)                        AS loans,
       ROUND(AVG(`default`) * 100, 2)  AS default_rate_pct,
       SUM(loan_amnt)                  AS loan_amount,
       SUM(CASE WHEN `default` = 1 THEN loan_amnt ELSE 0 END)
                                       AS defaulted_amount
FROM lending_club_loans
WHERE grade IN ('E', 'F', 'G')
  AND term LIKE '%60%'
  AND dti >= 20;
-- Result: 3,015 loans (3.02% of the book), 47.13% default rate,
--         $63,080,675 lent, $29,463,250 defaulted.
-- Contrast (grade A-B + 36-month term): 44,382 loans, 10.32% default.
