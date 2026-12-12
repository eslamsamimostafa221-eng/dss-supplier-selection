import pandas as pd
from methods import decision_tree

df = pd.DataFrame({
    "Option": ["X", "Y", "Z", "W"],
    "Cost": [500, 200, 900, 50],
    "Prob_High": [0.2, 0.9, 0.5, 0.1],
    "Prob_Low": [0.8, 0.1, 0.5, 0.9],
    "Result_High": [1000, 400, 1500, 300],
    "Result_Low": [100, 150, 200, 40],
})

result, best = decision_tree(df)
print(result[["Option", "EV", "Net_Gain"]])
print("Best:", best)