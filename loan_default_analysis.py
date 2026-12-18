"""
Bank Loan Default / Credit Risk Analysis
========================================
Dataset : Lending Club loans issued 2007-2014 (public mirror hosted by
          ValidMind on S3). The full file has 466,285 loans; after keeping
          only resolved loans (Fully Paid / Charged Off / Default, including
          the two "does not meet credit policy" variants) 230,795 loans
          remain. `lending-club-loans-sample.csv` in this folder is a
          stratified random sample of exactly 100,000 of those resolved
          loans (random_state=42, stratified on the default flag, so the
          sample default rate matches the resolved population).
Source  : https://vmai.s3.us-west-1.amazonaws.com/datasets/lending_club_loan_data_2007_2014.csv

Run:  python3 loan_default_analysis.py
Outputs: findings.json + charts/*.png, and prints the key findings.
Every number printed/written is computed from the CSV in this folder.
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
CHARTS = HERE / "charts"
CHARTS.mkdir(exist_ok=True)

DEFAULT_STATUSES = {
    "Charged Off",
    "Default",
    "Does not meet the credit policy. Status:Charged Off",
}
PAID_STATUSES = {
    "Fully Paid",
    "Does not meet the credit policy. Status:Fully Paid",
}

plt.rcParams.update({"figure.dpi": 150, "axes.titlesize": 12,
                     "axes.labelsize": 10, "xtick.labelsize": 9,
                     "ytick.labelsize": 9})
NAVY, RED, GREY = "#1f4e79", "#c0392b", "#7f8c8d"


def load_and_clean() -> pd.DataFrame:
    df = pd.read_csv(HERE / "lending-club-loans-sample.csv", low_memory=False)
    df = df[df["loan_status"].isin(DEFAULT_STATUSES | PAID_STATUSES)].copy()
    df["default"] = df["loan_status"].isin(DEFAULT_STATUSES).astype(int)

    # term: " 36 months" -> 36
    df["term_months"] = df["term"].astype(str).str.extract(r"(\d+)").astype(float)
    # emp_length: "< 1 year" -> 0, "10+ years" -> 10, "n/a" -> NaN
    emp = (df["emp_length"].astype(str).str.strip()
           .replace({"< 1 year": "0", "10+ years": "10", "n/a": None, "nan": None})
           .str.extract(r"(\d+)")[0])
    df["emp_years"] = pd.to_numeric(emp, errors="coerce")
    for col in ["loan_amnt", "int_rate", "annual_inc", "dti", "revol_util",
                "installment", "total_pymnt", "total_rec_prncp", "recoveries"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["loan_to_income"] = df["loan_amnt"] / df["annual_inc"].replace(0, pd.NA)
    return df


def rate_table(df, col, order=None, min_n=200):
    g = (df.groupby(col, dropna=True, observed=True)
           .agg(loans=("default", "size"), defaults=("default", "sum"),
                default_rate_pct=("default", lambda s: round(s.mean() * 100, 2)))
           .reset_index())
    g = g[g["loans"] >= min_n]
    if order:
        g[col] = pd.Categorical(g[col], categories=order, ordered=True)
        g = g.sort_values(col)
    else:
        g = g.sort_values("default_rate_pct", ascending=False)
    return g


def band(df, col, bins, labels):
    df = df.copy()
    df["_band"] = pd.cut(df[col], bins=bins, labels=labels, include_lowest=True)
    return rate_table(df, "_band", order=labels)


def bar(table, x, title, fname, xlabel="", highlight_max=True):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    colors = [GREY] * len(table)
    if highlight_max and len(table):
        colors[int(table["default_rate_pct"].values.argmax())] = RED
    ax.bar(table[x].astype(str), table["default_rate_pct"], color=colors)
    for i, (rate, n) in enumerate(zip(table["default_rate_pct"], table["loans"])):
        ax.text(i, rate + 0.6, f"{rate:.1f}%\n(n={n:,})", ha="center", fontsize=8)
    ax.set_title(title)
    ax.set_ylabel("Default rate (%)")
    ax.set_xlabel(xlabel)
    ax.set_ylim(0, max(table["default_rate_pct"]) * 1.25)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(CHARTS / fname)
    plt.close(fig)


def main():
    df = load_and_clean()
    f = {}
    f["loans_analysed"] = int(len(df))
    f["defaults"] = int(df["default"].sum())
    f["overall_default_rate_pct"] = round(df["default"].mean() * 100, 2)
    f["total_loan_amount_usd"] = int(df["loan_amnt"].sum())
    d = df[df["default"] == 1]
    p = df[df["default"] == 0]
    f["defaulted_loan_amount_usd"] = int(d["loan_amnt"].sum())
    f["defaulted_share_of_amount_pct"] = round(
        d["loan_amnt"].sum() / df["loan_amnt"].sum() * 100, 2)
    # principal actually lost on defaults = loan amount - principal repaid - recoveries
    f["principal_lost_usd"] = int(
        (d["loan_amnt"] - d["total_rec_prncp"] - d["recoveries"]).sum())
    f["recovery_rate_on_defaulted_principal_pct"] = round(
        (d["total_rec_prncp"].sum() + d["recoveries"].sum())
        / d["loan_amnt"].sum() * 100, 2)

    for name, frame in [("defaulters", d), ("non_defaulters", p)]:
        f[name] = {
            "avg_loan_amnt": round(frame["loan_amnt"].mean()),
            "median_loan_amnt": int(frame["loan_amnt"].median()),
            "avg_annual_inc": round(frame["annual_inc"].mean()),
            "median_annual_inc": int(frame["annual_inc"].median()),
            "avg_int_rate_pct": round(frame["int_rate"].mean(), 2),
            "avg_dti": round(frame["dti"].mean(), 2),
            "avg_revol_util_pct": round(frame["revol_util"].mean(), 2),
            "avg_loan_to_income": round(frame["loan_to_income"].mean(), 3),
        }

    tables = {}
    tables["by_grade"] = rate_table(df, "grade", order=list("ABCDEFG"))
    tables["by_term"] = rate_table(df, "term_months", order=[36.0, 60.0])
    tables["by_purpose"] = rate_table(df, "purpose")
    tables["by_home_ownership"] = rate_table(df, "home_ownership")
    tables["by_verification"] = rate_table(df, "verification_status")
    tables["by_int_rate_band"] = band(
        df, "int_rate", [0, 8, 11, 14, 17, 20, 100],
        ["<8%", "8-11%", "11-14%", "14-17%", "17-20%", "20%+"])
    tables["by_income_band"] = band(
        df, "annual_inc", [0, 30000, 50000, 75000, 100000, 150000, 10**9],
        ["<30k", "30-50k", "50-75k", "75-100k", "100-150k", "150k+"])
    tables["by_loan_amount_band"] = band(
        df, "loan_amnt", [0, 5000, 10000, 15000, 20000, 25000, 10**9],
        ["<5k", "5-10k", "10-15k", "15-20k", "20-25k", "25k+"])
    tables["by_emp_length"] = band(
        df, "emp_years", [-1, 0, 2, 5, 9, 10],
        ["<1 yr", "1-2 yrs", "3-5 yrs", "6-9 yrs", "10+ yrs"])
    tables["by_dti_band"] = band(
        df, "dti", [0, 10, 15, 20, 25, 30, 100],
        ["<10", "10-15", "15-20", "20-25", "25-30", "30+"])
    tables["by_delinq"] = band(
        df, "delinq_2yrs", [-1, 0, 1, 2, 100],
        ["0", "1", "2", "3+"])

    for key, t in tables.items():
        f[key] = t.astype(object).where(pd.notna(t), None).to_dict("records")
        for rec in f[key]:
            for k, v in rec.items():
                if hasattr(v, "item"):
                    rec[k] = v.item()

    # Highest-risk segment: grade E-G + 60-month term + DTI >= 20
    seg = df[df["grade"].isin(list("EFG")) & (df["term_months"] == 60)
             & (df["dti"] >= 20)]
    f["highest_risk_segment"] = {
        "definition": "Grade E-G + 60-month term + DTI >= 20",
        "loans": int(len(seg)),
        "share_of_loans_pct": round(len(seg) / len(df) * 100, 2),
        "default_rate_pct": round(seg["default"].mean() * 100, 2),
        "loan_amount_usd": int(seg["loan_amnt"].sum()),
        "defaulted_amount_usd": int(seg.loc[seg["default"] == 1, "loan_amnt"].sum()),
    }
    # Safer segment for contrast: grade A-B + 36-month term
    safe = df[df["grade"].isin(list("AB")) & (df["term_months"] == 36)]
    f["low_risk_segment"] = {
        "definition": "Grade A-B + 36-month term",
        "loans": int(len(safe)),
        "share_of_loans_pct": round(len(safe) / len(df) * 100, 2),
        "default_rate_pct": round(safe["default"].mean() * 100, 2),
    }
    # What-if: cap 60-month share — if 60m loans defaulted at the 36m rate
    r36 = df.loc[df["term_months"] == 36, "default"].mean()
    n60 = int((df["term_months"] == 60).sum())
    actual60 = int(df.loc[df["term_months"] == 60, "default"].sum())
    f["what_if_60m_at_36m_rate"] = {
        "loans_60m": n60, "actual_defaults_60m": actual60,
        "expected_defaults_at_36m_rate": int(round(n60 * r36)),
        "defaults_avoided": int(actual60 - round(n60 * r36)),
    }

    (HERE / "findings.json").write_text(json.dumps(f, indent=2, default=str))

    bar(tables["by_grade"], "grade",
        "Default rate by credit grade", "default_by_grade.png", "Lending Club grade")
    bar(tables["by_int_rate_band"], "_band",
        "Default rate by interest-rate band", "default_by_int_rate.png", "Interest rate")
    bar(tables["by_purpose"].head(10), "purpose",
        "Default rate by loan purpose (top 10 riskiest)", "default_by_purpose.png", "Purpose")
    bar(tables["by_term"], "term_months",
        "Default rate by loan term", "default_by_term.png", "Term (months)")
    bar(tables["by_income_band"], "_band",
        "Default rate by annual income band (USD)", "default_by_income.png", "Annual income")
    bar(tables["by_dti_band"], "_band",
        "Default rate by debt-to-income (DTI) band", "default_by_dti.png", "DTI")

    print(json.dumps(f, indent=2, default=str))


if __name__ == "__main__":
    main()
