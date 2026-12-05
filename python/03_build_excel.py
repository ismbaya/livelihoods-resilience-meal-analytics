"""
03_build_excel.py - formula-driven Excel dashboard for the livelihoods survey.

Output: excel/livelihoods_dashboard.xlsx
Filters: LGA, sex, training type. Every tile and chart is a formula on the Data sheet.
"""
from pathlib import Path
import pandas as pd
from excel_dashboard import Dashboard

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "clean" / "households_clean.csv")
df = df.drop(columns=["respondent_id_original"])

d = Dashboard(
    "Livelihoods and Resilience Programme | Kebbi State outcome dashboard",
    f"Household survey, {len(df)} respondents in {df.lga.nunique()} LGAs. Income in naira (NGN), before vs after the programme.",
    df, [("LGA", "lga"), ("Sex", "sex"), ("Training received", "training_received")])

d.kpis([
    ("Households reached", d.count(), "#,##0"),
    ("Income increased", d.metric("pct", "income_increased"), "0.0%"),
    ("Avg income before (NGN)", d.metric("avg", "income_before_ngn"), "#,##0"),
    ("Avg income after (NGN)", d.metric("avg", "income_after_ngn"), "#,##0"),
    ("On a safety net", d.metric("pct", "social_safety_net_enrolled"), "0.0%"),
    ("Complaints resolved", f'IFERROR({d.count(d.rng("complaint_resolved") + ",\"Yes\"")}/'
                            f'{d.count(d.rng("complaint_submitted") + ",\"Yes\"")},"")', "0.0%"),
])

lgas = df.groupby("lga")["income_change_ngn"].mean().sort_values(ascending=False).index.tolist()
d.summary("Average monthly income by LGA (NGN)", "lga", lgas, [
    ("Before", "avg", "income_before_ngn", None, None, "#,##0"),
    ("After", "avg", "income_after_ngn", None, None, "#,##0"),
], chart="bar", y_title="NGN", fmt_chart="#,##0")

trainings = df["training_received"].value_counts().index.tolist()
d.summary("Average income gain by training type (NGN)", "training_received", trainings, [
    ("Avg income gain", "avg", "income_change_ngn", None, None, "#,##0"),
], chart="bar", horizontal=True, fmt_chart="#,##0")

groups = df["vulnerability_group"].value_counts().index.tolist()
d.summary("Households with higher income, by vulnerability group", "vulnerability_group", groups, [
    ("% income increased", "pct", "income_increased", "Yes", None, "0.0%"),
    ("% on safety net", "pct", "social_safety_net_enrolled", "Yes", None, "0.0%"),
], chart="bar", fmt_chart="0%")

d.summary("Complaint status", "complaint_resolved", ["Yes", "No", "Not applicable"], [
    ("Households", "count", None, None, None, "#,##0"),
], chart="doughnut", chart_title="Complaint status (Yes = resolved, No = open)")

d.summary("Respondents by sex", "sex", ["Female", "Male"], [
    ("Households", "count", None, None, None, "#,##0"),
], chart="pie")

ages = ["18-24", "25-35", "36-49", "50-59", "60+", "Unknown"]
d.summary("Average income gain by age group (NGN)", "age_group", ages, [
    ("Avg income gain", "avg", "income_change_ngn", None, None, "#,##0"),
], chart="bar", fmt_chart="#,##0")

d.add_notes([
    ("Source", "Household survey of programme participants, Kebbi State (training dataset, no names held)."),
    ("Cleaning", "See docs/data_quality_log.csv: recoded inconsistent codes, fixed two LGA spellings, set an impossible age (145) "
                 "to missing, applied complaint skip logic, flagged duplicate IDs and sex/group mismatches."),
    ("Income increased", "Share of households whose monthly income after the programme is above the baseline figure."),
    ("Avg income before/after", "Mean of reported monthly household income in NGN."),
    ("Complaints resolved", "Resolved complaints divided by complaints submitted. Households with no complaint are 'Not applicable'."),
    ("On a safety net", "Share of households enrolled in a social safety net programme."),
    ("Filters", "The yellow cells on the Dashboard sheet are drop-downs. 'All' removes the filter."),
    ("Caution", "Before/after comparison with no comparison group; changes cannot be attributed to the programme alone."),
])
out = ROOT / "excel" / "livelihoods_dashboard.xlsx"
d.save(out)
print("saved", out)
