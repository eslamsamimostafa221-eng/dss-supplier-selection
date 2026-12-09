# Hospital Location Selection DSS

Decision Support System that helps a medical group choose the best location for a new hospital in Cairo.

## Business Problem
A medical group wants to open a new hospital and must choose the best location from three alternatives.

## Alternatives
- Nasr City
- Tagamoa
- October

## Decision Criteria (Decision Matrix)
| Criterion | Weight (1-5) | Type |
|---|---|---|
| Quality | 5 | Higher is better |
| Time (patient arrival time) | 4 | Lower is better |
| Cost | 4 | Lower is better |
| Profit | 3 | Higher is better |
| Risk | 2 | Lower is better |

Scores are on a 1 (worst) to 5 (best) scale. For cost-type criteria, the cheaper or faster option gets the higher score.

## Techniques
1. **Decision Matrix:** score x weight for each criterion, then sum to get the TOTAL.
2. **Decision Tree:** EV = (P_high x Result_high) + (P_low x Result_low), then Net Gain = EV - Cost. Do Nothing = 0.

## Data Files
- `data/decision_matrix.csv`: weights and scores for each location.
- `data/decision_tree.csv`: cost, probabilities and results for each location.

The data is hypothetical and used for demonstration only.

## How to Run
```bash
pip install -r requirements.txt
streamlit run app.py
```