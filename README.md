# Supplier Selection DSS

Decision Support System that selects the best raw material supplier using Decision Matrix and Decision Analysis (Uncertainty & Risk).

**Status:** both methods work on hypothetical sample data.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
streamlit run app.py
```

## Data

`data/suppliers.csv` contains hypothetical sample data.
Cost, Delivery_Days and Risk: lower is better. Quality: higher is better.
Quality: 1-10 score. Risk: 1-10 score. Demand columns: expected profit per scenario.
