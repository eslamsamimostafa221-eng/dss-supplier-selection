import pandas as pd
from methods import decision_matrix

df = pd.DataFrame({
    "Criteria": ["A", "B", "C", "D"],
    "Weight": [10, 3, 7, 1],
    "Site 1": [2, 9, 4, 5],
    "Site 2": [8, 1, 6, 3],
    "Site 3": [5, 5, 5, 5],
    "Site 4": [7, 2, 9, 1],
})

weighted, totals, best = decision_matrix(df)
print(totals)
print("Best:", best)