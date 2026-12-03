# Data Cleaning & Reporting Automation

A deployable Streamlit application for automating common data-preprocessing tasks and producing audit-friendly reports.

## Features

- Upload CSV, XLSX, or XLS files
- Detect missing values, duplicate rows, and column-level quality metrics
- Remove duplicates (optional)
- Smart-fill numeric nulls with the median and text/date nulls with the mode (or `Unknown`)
- Optionally drop incomplete rows or preserve missing values
- Trim text whitespace and optionally standardize text case
- Detect date-like columns
- Preview original and cleaned data
- Download cleaned CSV, multi-sheet Excel report, and PDF summary
- Includes sample data, unit tests, Dockerfile, and GitHub Actions CI

## Tech stack

Python 3.11, Streamlit, Pandas, Plotly, OpenPyXL, ReportLab.

## Run locally (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal (normally http://localhost:8501).

If PowerShell blocks activation, run this once for the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Run with Docker

```bash
docker build -t data-cleaning-automation .
docker run --rm -p 8501:8501 data-cleaning-automation
```

Open http://localhost:8501.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and upload the contents of this project folder (not the ZIP file itself).
2. In Streamlit Community Cloud, select **New app**.
3. Choose the repository, branch, and `app.py` as the main file.
4. Deploy. The dependencies are listed in `requirements.txt`.

## Deploy on Render

1. Push the project to GitHub.
2. Create a new **Web Service** and connect the repository.
3. Use the Docker runtime and deploy. The included `Dockerfile` exposes port 8501.
   - Alternatively, use the start command: `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT`.

## Project structure

```text
data_cleaning_reporting_automation/
├── app.py
├── src/
│   ├── __init__.py
│   ├── cleaning.py
│   └── reporting.py
├── data/
│   └── sample_sales.csv
├── tests/
│   └── test_cleaning.py
├── .streamlit/config.toml
├── .github/workflows/ci.yml
├── requirements.txt
├── runtime.txt
├── Procfile
├── Dockerfile
└── README.md
```

## Data handling notes

- Smart fill is a baseline strategy, not a universal rule. Review the generated cleaning log and business context before using cleaned data for critical decisions.
- Date conversion is conservative: an object column is converted only when at least 85% of its non-empty values parse as dates.
- The PDF contains summary metrics and missing-value comparisons; the Excel file includes cleaned data, quality profiles, a cleaning summary, and a sample of the original data.
- Uploaded files are processed in the app session and are not written to a permanent database by this project.
