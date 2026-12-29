# Unemployment Analysis Dashboard

A descriptive Streamlit companion to the original CodeAlpha EDA notebook, using
monthly regional unemployment observations in India during 2020.

## Run

From the repository root:

```bash
cd CodeAlpha_Unemployment_Analysis_with_Python
python -m pip install -r requirements.txt
streamlit run app.py
```

The bundled `Unemployment_Rate_upto_11_2020.csv` loads automatically. You can also
upload a similarly structured CSV through the sidebar. Filter the selected data
by area, region and reporting month. The application shows row-level data,
quality checks, regional averages, monthly trends, and a matched-region
comparison, with filtered CSV download.

## Correct interpretation

- The bundled CSV contains 267 region-month observations across 27 regions.
- Its unemployment-rate values are regional observations; dashboard averages
  are **unweighted**, not national unemployment rates.
- Employment estimates are not added across months because this can count
  the same people repeatedly.
- In March and April 2020, the 26 regions represented in both months have
  unweighted mean rates of 10.60% and 22.24%, respectively (approximately +11.64
  percentage points). This is a descriptive, matched-region comparison, not
  a causal estimate of the pandemic's effect.
- The original notebook and data are retained unchanged. The dashboard checks
  date and rate validity, removes exact duplicate rows, rejects ambiguous
  duplicate region-month keys, and displays the number of excluded rows.

## Validation

```bash
python -m unittest discover -v
```

Includes tests for the original data, matched-month comparison, duplicate and
invalid rows, and Streamlit entry-point interactions.

Author: Syed Muhammad Abdullah. Educational/portfolio project; original
dataset and notebook retained.
