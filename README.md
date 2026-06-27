# PriceMyHome LA — Predicting Real Estate Prices from Property Features

CPSC 483 — Introduction to Machine Learning · Final Project · William Wang (individual)

PriceMyHome LA predicts the **assessed value** of a single-family home in Los Angeles
County from its physical and location features, using real LA County Assessor open data,
and analyzes which features most drive value. It is a supervised **regression** project
built with pandas and scikit-learn.

## Quick start

```bash
pip install -r requirements.txt
python download_data.py        # builds la_homes_raw.csv from the public LA County source
jupyter notebook PriceMyHome_LA.ipynb   # or open it in Google Colab
```

`download_data.py` pages through every single-family residence (UseCode `0101`) in the
LA County Assessor parcel service and writes `la_homes_raw.csv`. No API key is needed.
The data file is **not** committed — run the script to regenerate it.

## What it does

The notebook runs the full pipeline:

1. **Load** the downloaded assessor records.
2. **EDA** — distributions, target skew, and a map of homes colored by value.
3. **Cleaning** — keep genuine single-family homes, drop missing core fields, and remove
   physically implausible values and extreme outliers (multiple preprocessing steps).
4. **Feature engineering** — living area, beds, baths, lot size, age, a Proposition 13
   re-assessment proxy, a parsed quality grade, and coordinates; the target is `log(value)`.
5. **Modeling** — compare four regressors against a mean baseline.
6. **Analysis** — feature importance computed two ways (with and without the Prop 13 proxy)
   to separate the tax-rule effect from the true property-feature effects.

## Results (held-out test set)

| Model | RMSE | MAE | R² (log) |
|---|---|---|---|
| Baseline (mean) | $817,699 | $552,493 | 0.00 |
| Linear Regression | $386,888 | $225,126 | 0.849 |
| Decision Tree | $322,197 | $184,140 | 0.893 |
| **Random Forest** | **$268,239** | **$152,919** | **0.931** |
| Gradient Boosting | $275,922 | $161,417 | 0.926 |

Key finding: assessed value is driven most by the **Proposition 13** re-assessment clock;
among *physical* features, **living area and location** matter most.

## Repository layout

| Path | Purpose |
|------|---------|
| `download_data.py` | fetches single-family records from the LA County Assessor service |
| `PriceMyHome_LA.ipynb` | the full analysis: EDA, cleaning, features, models, evaluation |
| `requirements.txt` | Python dependencies |

## Contribution and reuse

Standard open-source libraries (pandas, scikit-learn, matplotlib) and their model classes
are reused as-is. The contribution is the application: assembling and cleaning the real LA
County dataset, the full preprocessing and feature-engineering pipeline (including the
Proposition 13 proxy), the model comparison against a baseline, and the feature-importance
analysis of what drives home value.

## Data source

Los Angeles County Assessor parcel layer, LA County Enterprise GIS (public open data):
`https://public.gis.lacounty.gov/public/rest/services/LACounty_Cache/LACounty_Parcel/MapServer/0`
