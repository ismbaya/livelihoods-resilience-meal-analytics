# Livelihoods and resilience programme: outcome analytics (Kebbi State)

An end-to-end MEAL analytics project on a household survey of 150 programme participants in Kebbi State, Nigeria. The raw file is cleaned in Python, the indicators are defined once in SQL, and the same numbers then feed four outputs: an Excel dashboard, a Power BI report, a QGIS map project and an interactive web dashboard.

**Live web dashboard:** enable GitHub Pages on the `docs/` folder and it is served at `https://ismbaya.github.io/livelihoods-resilience-meal-analytics/`.

![Web dashboard](docs/images/html_dashboard.png)

## What the data says

- 96% of households reported a higher monthly income after the programme. Average income rose from ₦69,614 to ₦90,065, an increase of 29.4%.
- Gains were uneven across LGAs. Aleiro (+45%) and Maiyama (+42%) did best; Shanga (+19%) and Dandi (+22%) trailed.
- Business Skills training had the largest percentage gain (+37%). VSLA groups had the smallest average gain (₦18,533 a month), though they reached the most households.
- 47% of households were on a social safety net.
- 80 households raised a complaint and 51% of those complaints were resolved. Shanga and Argungu had no resolved complaints, which is the clearest accountability follow-up.

This is a before and after comparison with no comparison group, so the change cannot be credited to the programme alone.

![Income change map](docs/images/map_income_change.png)

## Data quality

The raw file had problems that would have changed the results if left alone. `python/01_clean.py` fixes or flags each one and writes every change to `docs/data_quality_log.csv` (77 entries).

| Issue | Records | What I did |
|---|---|---|
| Complaint marked resolved where none was submitted | 33 | Applied skip logic: set to "Not applicable" |
| Men recorded under "Women" or "Female-headed household" | 23 | Kept and flagged for field verification |
| Income fell after the programme | 6 | Kept (plausible) and listed for follow-up |
| Misspelt LGA names (Birnin Kebiby, Jegga) | 2 | Corrected against the 21 official Kebbi LGAs |
| Same respondent ID on two different households | 2 | Kept both, suffixed the second ID, flagged |
| Same household ID in two LGAs | 2 | Flagged |
| Age of 145 | 1 | Set to missing |
| Codes such as "F", "Y", "Business skill" | 4 | Recoded |
| Header cell holding an ID ("RH1001") | 1 | Renamed the column |

## Power BI dashboard

The report is in [`powerbi/LivelihoodsDashboard.pbix`](powerbi/LivelihoodsDashboard.pbix) (also saved as a Power BI project, `.pbip`, in the same folder).

**Outcomes overview**

![Outcomes overview](powerbi/screens/page1-outcomes-overview.png)

**Equity and accountability**

![Equity and accountability](powerbi/screens/page2-equity-accountability.png)

**Data quality**

![Data quality](powerbi/screens/page3-data-quality.png)

To refresh, open the .pbix, go to Transform data > Edit parameters, and set DataFolder to the data\clean folder wherever you cloned this repo, ending with a backslash. It ships set to `C:\PortfolioData\livelihoods-resilience-meal-analytics\data\clean\`.

## How it is built

| Step | Tool | Files |
|---|---|---|
| Clean | Python (pandas) | `python/01_clean.py` |
| Query | SQL (SQLite, PostgreSQL-compatible) | `sql/01_schema.sql`, `sql/02_indicator_views.sql`, `sql/03_analysis_queries.sql` |
| Visualise | Excel | `excel/livelihoods_dashboard.xlsx` (built by `python/03_build_excel.py`) |
| Visualise | Power BI | `powerbi/LivelihoodsDashboard.pbip` (built by `python/04_build_powerbi.py`) |
| Map | QGIS | `qgis/kebbi_livelihoods.qgz`, maps in `outputs/maps/` |
| Publish | HTML, Leaflet, Chart.js | `docs/index.html` (built by `python/06_build_html.py`) |

The SQL views hold the indicator definitions (income increased, change in average income, safety net cover, complaint resolution rate). Query results are saved to `outputs/sql_results/` and I checked the Excel, Power BI and web numbers against them.

### Excel dashboard
Three drop-down filters (LGA, sex, training type) drive every tile and chart through `COUNTIFS` and `AVERAGEIFS` formulas, so nothing on the dashboard is pasted. The Notes sheet defines each indicator.

![Excel dashboard](docs/images/excel_dashboard.png)

### Power BI
A Power BI Project (PBIP) with a TMDL semantic model, 13 DAX measures in display folders, and three report pages: outcomes overview, equity and accountability, and data quality. To open it:

1. Open `powerbi/LivelihoodsDashboard.pbip` in Power BI Desktop (enable the PBIP preview feature in older versions).
2. Transform data > Edit parameters: set `DataFolder` to your local `data\clean\` path, ending with a backslash.
3. Refresh, then File > Save as `.pbix` if you want a single file.

### QGIS
`qgis/kebbi_livelihoods.qgz` uses relative paths, so it opens wherever the repo is cloned. Layers: LGA choropleth of income change (Jenks classes), complaint resolution rate, unsurveyed LGAs in grey, the state outline and an optional OpenStreetMap basemap. Two print layouts export to `outputs/maps/` as PNG and PDF. `qgis/build_qgis_project.py` rebuilds the project with PyQGIS.

## Run it yourself

```bash
pip install -r requirements.txt
python run_all.py                      # clean, SQL, Excel, Power BI, geodata, web page
python-qgis qgis/build_qgis_project.py # optional, from the OSGeo4W shell on Windows
```

## Repository layout

```
data/raw/          survey file as received (programme names removed)
data/clean/        households_clean.csv
data/geo/          Kebbi LGA boundaries and the joined indicator layer
python/            numbered pipeline scripts and three small helper modules
sql/               schema, indicator views, analysis queries
excel/  powerbi/  qgis/  docs/ (web dashboard, data quality log, images)
outputs/           SQL results and exported maps
```

## Sources and data protection

- Survey: training dataset of a livelihoods programme in Kebbi State. It holds IDs only, no names or phone numbers. Programme and organisation names were removed before publishing.
- Boundaries: Nigeria LGA polygons (2003 edition) from the open-source [naijR](https://github.com/ropensci/naijR) package. LGA boundaries have changed little since, but check against the latest official set before operational use.

## How AI was used

I used Claude to draft parts of the Python, SQL and the web page. I checked the outputs against the source file and a hand count of key indicators, and the SQL results are the reference the other outputs are tested against. No personal data was shared with the AI tool.

## Author

Simon Mbaya James, MEAL and data analyst. [LinkedIn](https://www.linkedin.com/in/ismbaya) | [Portfolio](https://linktr.ee/ismbaya)
