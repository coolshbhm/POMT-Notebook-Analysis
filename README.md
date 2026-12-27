# POMT Notebook Analysis Project

An enterprise-grade analysis and interactive dashboard system designed to evaluate school notebook collection compliance, quality, and curriculum pacing compliance.

## Project Structure
```
├── POMT NB ANALYSIS.xlsx             # Raw original Excel data
├── cleaned_pomt_notebook_analysis.csv # Processed standard clean dataset
├── app.py                            # Streamlit dashboard application
├── requirements.txt                  # Python external library dependencies
├── README.md                         # Project documentation and guide
└── reports/
    └── POMT_Notebook_Analysis_Report.xlsx # Multi-sheet styled Excel report
```

## Data Files & Generated Reports
- **`cleaned_pomt_notebook_analysis.csv`**: The clean source of truth dataset. All raw percentages are transformed into floats, and duplicates have been resolved.
- **`reports/POMT_Notebook_Analysis_Report.xlsx`**: A beautifully formatted multi-sheet workbook containing executive summaries grouped by Grade, Section, and Subject with auto-adjusted dimensions and standard formatting rules.

## How to Run the Streamlit App Locally
1. Ensure you have Python installed (version 3.8 or higher is recommended).
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the interactive Streamlit application:
   ```bash
   streamlit run app.py
   ```
4. Access the dashboard in your browser via the local URL displayed in the terminal (typically `http://localhost:8501`).
