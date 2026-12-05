"""
04_build_powerbi.py - generate the Power BI project in powerbi/.

Open powerbi/LivelihoodsDashboard.pbip in Power BI Desktop, go to
Transform data > Edit parameters, point DataFolder at this repo's data/clean/
folder (keep the trailing backslash), then Refresh.
"""
from pathlib import Path
import pbip_builder as pb

ROOT = Path(__file__).resolve().parents[1]
T = "households"
cols = [("respondent_id", "string"), ("household_id", "string"), ("state", "string"), ("lga", "string"),
        ("ward", "string"), ("community", "string"), ("sex", "string"), ("age", "int64"),
        ("age_group", "string"), ("vulnerability_group", "string"), ("disability_status", "string"),
        ("training_received", "string"), ("social_safety_net_enrolled", "string"),
        ("income_before_ngn", "int64"), ("income_after_ngn", "int64"), ("income_change_ngn", "int64"),
        ("income_change_pct", "double"), ("income_increased", "string"), ("complaint_submitted", "string"),
        ("complaint_resolved", "string"), ("flag_household_id_duplicate", "string"),
        ("flag_sex_group_mismatch", "string")]

M = [
    ("Total Households", f"COUNTROWS({T})", "#,0", "Reach"),
    ("Female Share", f'DIVIDE(CALCULATE([Total Households], {T}[sex] = "Female"), [Total Households])', "0.0%", "Reach"),
    ("Income Increased %", f'DIVIDE(CALCULATE([Total Households], {T}[income_increased] = "Yes"), [Total Households])', "0.0%", "Outcomes"),
    ("Avg Income Before", f"AVERAGE({T}[income_before_ngn])", "#,0", "Outcomes"),
    ("Avg Income After", f"AVERAGE({T}[income_after_ngn])", "#,0", "Outcomes"),
    ("Avg Income Gain", f"AVERAGE({T}[income_change_ngn])", "#,0", "Outcomes"),
    ("Avg Income Change %", "DIVIDE([Avg Income After] - [Avg Income Before], [Avg Income Before])", "0.0%", "Outcomes"),
    ("Safety Net %", f'DIVIDE(CALCULATE([Total Households], {T}[social_safety_net_enrolled] = "Yes"), [Total Households])', "0.0%", "Outcomes"),
    ("Complaints Submitted", f'CALCULATE([Total Households], {T}[complaint_submitted] = "Yes")', "#,0", "Accountability"),
    ("Complaints Resolved", f'CALCULATE([Total Households], {T}[complaint_resolved] = "Yes")', "#,0", "Accountability"),
    ("Open Complaints", "[Complaints Submitted] - [Complaints Resolved]", "#,0", "Accountability"),
    ("Complaint Resolution %", "DIVIDE([Complaints Resolved], [Complaints Submitted])", "0.0%", "Accountability"),
    ("Records Flagged", f'CALCULATE([Total Households], FILTER({T}, {T}[flag_household_id_duplicate] = "Yes" '
                        f'|| {T}[flag_sex_group_mismatch] = "Yes" || ISBLANK({T}[age])))', "#,0", "Data quality"),
]
measures = [{"name": n, "dax": d, "format": f, "folder": g} for n, d, f, g in M]
c = lambda col: ("column", T, col)
m = lambda name: ("measure", name)

slicers = [
    {"type": "slicer", "pos": (20, 10, 300, 70), "title": "LGA", "fields": {"Values": [c("lga")]}},
    {"type": "slicer", "pos": (330, 10, 300, 70), "title": "Sex", "fields": {"Values": [c("sex")]}},
    {"type": "slicer", "pos": (640, 10, 300, 70), "title": "Training", "fields": {"Values": [c("training_received")]}},
    {"type": "slicer", "pos": (950, 10, 310, 70), "title": "Vulnerability group", "fields": {"Values": [c("vulnerability_group")]}},
]

pages = [
    {"name": "Outcomes overview", "visuals": slicers + pb.kpi_row(
        ["Total Households", "Income Increased %", "Avg Income Before", "Avg Income After", "Avg Income Change %", "Safety Net %"], y=90) + [
        {"type": "clusteredColumnChart", "pos": (20, 215, 820, 245), "title": "Average monthly income by LGA, before and after (NGN)",
         "fields": {"Category": [c("lga")], "Y": [m("Avg Income Before"), m("Avg Income After")]}, "sort": m("Avg Income After")},
        {"type": "donutChart", "pos": (850, 215, 410, 245), "title": "Respondents by sex",
         "fields": {"Category": [c("sex")], "Y": [m("Total Households")]}},
        {"type": "clusteredBarChart", "pos": (20, 470, 620, 240), "title": "Average income gain by training type (NGN)",
         "fields": {"Category": [c("training_received")], "Y": [m("Avg Income Gain")]}, "sort": m("Avg Income Gain")},
        {"type": "clusteredColumnChart", "pos": (650, 470, 610, 240), "title": "Average income gain by age group (NGN)",
         "fields": {"Category": [c("age_group")], "Y": [m("Avg Income Gain")]}},
    ]},
    {"name": "Equity and accountability", "visuals": slicers + pb.kpi_row(
        ["Female Share", "Complaints Submitted", "Complaints Resolved", "Open Complaints", "Complaint Resolution %"], y=90) + [
        {"type": "clusteredBarChart", "pos": (20, 215, 620, 260), "title": "Income increased and safety net cover by vulnerability group",
         "fields": {"Category": [c("vulnerability_group")], "Y": [m("Income Increased %"), m("Safety Net %")]}},
        {"type": "clusteredColumnChart", "pos": (650, 215, 610, 260), "title": "Complaints submitted and resolved by LGA",
         "fields": {"Category": [c("lga")], "Y": [m("Complaints Submitted"), m("Complaints Resolved")]}, "sort": m("Complaints Submitted")},
        {"type": "tableEx", "pos": (20, 485, 1240, 225), "title": "LGA indicator table",
         "fields": {"Values": [c("lga"), m("Total Households"), m("Avg Income Before"), m("Avg Income After"),
                               m("Avg Income Change %"), m("Income Increased %"), m("Safety Net %"), m("Complaint Resolution %")]}},
    ]},
    {"name": "Data quality", "visuals": pb.kpi_row(["Total Households", "Records Flagged"], y=20, width=600) + [
        {"type": "tableEx", "pos": (20, 150, 1240, 560), "title": "Records flagged for field verification",
         "fields": {"Values": [c("respondent_id"), c("household_id"), c("lga"), c("sex"), c("vulnerability_group"), c("age"),
                               c("flag_household_id_duplicate"), c("flag_sex_group_mismatch"), c("complaint_resolved")]}},
    ]},
]

pb.build(ROOT / "powerbi", "LivelihoodsDashboard", [{"name": T, "csv": "households_clean.csv", "columns": cols}],
         measures, pages,
         data_folder=r"C:\PortfolioData\Documents\GitHub\livelihoods-resilience-meal-analytics\data\clean" + "\\")
print("Power BI project written to powerbi/")
