# COVID-19 Dashboard — CP321 A4

Flask + Plotly dashboard visualizing COVID-19 case and vaccination trends across 5 countries (2020–2024).

## Setup

```bash
pip install flask plotly pandas
```

## Run

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

> **Note (Mac users):** If you get a 404, go to System Settings → General → AirDrop & Handoff → turn off **AirPlay Receiver**, then restart.

## Files

```
CP321_RH_A4/
├── app.py                      # Flask app + data cleaning
├── COVID_Country_Samplev1.csv  # Dataset
└── templates/
    └── index.html              # Dashboard UI
```