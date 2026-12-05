"""
02_run_sql.py - load the clean data into SQLite (outputs/livelihoods.db),
build the indicator views and export every named query to outputs/sql_results/.

Run from the repo root:  python python/02_run_sql.py
"""
from pathlib import Path
import sql_runner

ROOT = Path(__file__).resolve().parents[1]
sql_runner.run(ROOT, "livelihoods.db", {"households": "households_clean.csv"})
