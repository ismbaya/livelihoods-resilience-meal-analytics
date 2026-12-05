"""
01_clean.py - clean the Kebbi livelihoods household survey.

Reads data/raw/household_survey_raw.xlsx, fixes the problems found during
profiling, writes data/clean/households_clean.csv and a data quality log
(docs/data_quality_log.csv) so every change can be traced back to a row.

Run from the repo root:  python python/01_clean.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "household_survey_raw.xlsx"
CLEAN = ROOT / "data" / "clean"
DOCS = ROOT / "docs"
CLEAN.mkdir(parents=True, exist_ok=True)

log = []


def note(row_id, field, issue, before, after, action):
    log.append({"respondent_id": row_id, "field": field, "issue": issue,
                "value_before": before, "value_after": after, "action": action})


df = pd.read_excel(RAW)
n_raw = len(df)

# 1. Headers: the first column is labelled "RH1001" (an ID value) instead of a
#    field name. Data rows start at RH1002, so nothing is lost; rename it.
first_id = df.columns[0]
df = df.rename(columns={first_id: "Respondent ID"})
note("(header)", "Respondent ID", "Column header held an ID value", first_id, "Respondent ID",
     "Renamed column")

df.columns = (df.columns.str.strip().str.lower()
              .str.replace(r"\(ngn\)", "ngn", regex=True)
              .str.replace(r"[^a-z0-9]+", "_", regex=True).str.strip("_"))

# 2. Inconsistent codes
recode = {
    "sex": {"F": "Female", "M": "Male"},
    "disability_status": {"Y": "Yes", "N": "No"},
    "social_safety_net_enrolled": {"Y": "Yes", "N": "No"},
    "training_received": {"Business skill": "Business Skills"},
    # LGA spellings checked against the 21 official Kebbi LGAs
    "lga": {"Birnin Kebiby": "Birnin Kebbi", "Jegga": "Jega"},
}
for col, mapping in recode.items():
    for bad, good in mapping.items():
        hits = df.index[df[col] == bad]
        for i in hits:
            note(df.at[i, "respondent_id"], col, "Inconsistent code", bad, good, "Recoded")
        df.loc[hits, col] = good

KEBBI_LGAS = {"Aleiro", "Arewa Dandi", "Argungu", "Augie", "Bagudo", "Birnin Kebbi", "Bunza", "Dandi",
              "Fakai", "Gwandu", "Jega", "Kalgo", "Koko/Besse", "Maiyama", "Ngaski", "Sakaba", "Shanga",
              "Suru", "Danko Wasagu", "Yauri", "Zuru"}
unknown = set(df["lga"].dropna()) - KEBBI_LGAS
assert not unknown, f"LGA names not in the official list: {unknown}"

# 3. Duplicate respondent IDs: different households share one ID, so both are kept
#    and the second gets a suffix. The original ID stays in its own column.
df["respondent_id_original"] = df["respondent_id"]
dup = df["respondent_id"].duplicated(keep="first")
for i in df.index[dup]:
    new = df.at[i, "respondent_id"] + "-B"
    note(df.at[i, "respondent_id"], "respondent_id", "Duplicate ID on a different household",
         df.at[i, "respondent_id"], new, "Kept record, suffixed ID, flagged for field verification")
    df.at[i, "respondent_id"] = new

hh_dup = df["household_id"].duplicated(keep=False)
for i in df.index[hh_dup]:
    note(df.at[i, "respondent_id"], "household_id", "Household ID used twice in different LGAs",
         df.at[i, "household_id"], df.at[i, "household_id"], "Kept, flagged for field verification")
df["flag_household_id_duplicate"] = hh_dup.map({True: "Yes", False: "No"})

# 4. Out-of-range and missing values
bad_age = df["age"].notna() & ~df["age"].between(18, 100)
for i in df.index[bad_age]:
    note(df.at[i, "respondent_id"], "age", "Age outside 18-100", df.at[i, "age"], None, "Set to missing")
df.loc[bad_age, "age"] = np.nan
for i in df.index[df["age"].isna() & ~bad_age]:
    note(df.at[i, "respondent_id"], "age", "Missing age", None, None, "Left missing")

for col, fill in {"ward": "Not recorded", "vulnerability_group": "Not recorded"}.items():
    for i in df.index[df[col].isna()]:
        note(df.at[i, "respondent_id"], col, "Missing value", None, fill, "Filled with label")
    df[col] = df[col].fillna(fill)

# 5. Skip logic: a complaint can only be resolved if one was submitted
skip = df["complaint_submitted"] == "No"
broken = skip & (df["complaint_resolved"] == "Yes")
for i in df.index[broken]:
    note(df.at[i, "respondent_id"], "complaint_resolved", "Resolved = Yes but no complaint submitted",
         "Yes", "Not applicable", "Recoded (skip logic)")
df.loc[skip, "complaint_resolved"] = "Not applicable"

# 6. Consistency: men recorded under women-only vulnerability groups
odd = (df["sex"] == "Male") & df["vulnerability_group"].isin(["Women", "Female-headed household"])
for i in df.index[odd]:
    note(df.at[i, "respondent_id"], "vulnerability_group", "Male respondent in a women-only group",
         df.at[i, "vulnerability_group"], df.at[i, "vulnerability_group"], "Kept, flagged for field verification")
df["flag_sex_group_mismatch"] = np.where(odd, "Yes", "No")

# 7. Derived indicators
df["income_change_ngn"] = df["income_after_ngn"] - df["income_before_ngn"]
df["income_change_pct"] = (df["income_change_ngn"] / df["income_before_ngn"] * 100).round(1)
df["income_increased"] = np.where(df["income_change_ngn"] > 0, "Yes", "No")
df["age_group"] = pd.cut(df["age"], [17, 24, 35, 49, 59, 120],
                         labels=["18-24", "25-35", "36-49", "50-59", "60+"]).astype(str).replace("nan", "Unknown")
df["state"] = "Kebbi"
for i in df.index[df["income_change_ngn"] < 0]:
    note(df.at[i, "respondent_id"], "income_after_ngn", "Income fell after the programme",
         df.at[i, "income_before_ngn"], df.at[i, "income_after_ngn"], "Kept (plausible), flagged for follow-up")

cols = ["respondent_id", "respondent_id_original", "household_id", "state", "lga", "ward", "community",
        "sex", "age", "age_group", "vulnerability_group", "disability_status", "training_received",
        "social_safety_net_enrolled", "income_before_ngn", "income_after_ngn", "income_change_ngn",
        "income_change_pct", "income_increased", "complaint_submitted", "complaint_resolved",
        "flag_household_id_duplicate", "flag_sex_group_mismatch"]
df = df[cols]
df["age"] = df["age"].astype("Int64")
df.to_csv(CLEAN / "households_clean.csv", index=False)

pd.DataFrame(log).to_csv(DOCS / "data_quality_log.csv", index=False)
print(f"Raw rows: {n_raw} | clean rows: {len(df)} | issues logged: {len(log)}")
print(pd.DataFrame(log)["issue"].value_counts().to_string())
