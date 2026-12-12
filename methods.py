import pandas as pd


def decision_matrix(df):
    """
    Decision Matrix:
    TOTAL for each site = sum of (score x weight) over all criteria.

    df columns: Criteria, Weight, then one column per site (any number of sites).
    Any number of criteria and any numeric values are accepted.
    """
    df = df.copy()

    sites = [c for c in df.columns if c not in ("Criteria", "Weight")]
    if len(sites) == 0:
        raise ValueError("Add at least one site column.")
    if len(df) == 0:
        raise ValueError("Add at least one criterion.")

    # make sure all numbers are numeric
    df["Weight"] = pd.to_numeric(df["Weight"], errors="coerce")
    for s in sites:
        df[s] = pd.to_numeric(df[s], errors="coerce")

    if df[["Weight"] + sites].isnull().any().any():
        raise ValueError("All weights and scores must be numbers (no empty cells).")

    # score x weight for each criterion
    weighted = df[sites].multiply(df["Weight"], axis=0)
    weighted.insert(0, "Criteria", df["Criteria"])

    # TOTAL for each site, sorted from best to worst
    totals = df[sites].multiply(df["Weight"], axis=0).sum()
    totals = totals.sort_values(ascending=False)

    best_site = totals.index[0]
    return weighted, totals, best_site


def decision_tree(df):
    """
    Decision Tree:
    EV = (P_high x Result_high) + (P_low x Result_low)
    Net Gain = EV - Cost
    Do Nothing = 0

    df columns: Option, Cost, Prob_High, Prob_Low, Result_High, Result_Low
    Any number of options and any numeric values are accepted.
    """
    df = df.copy()

    cols = ["Cost", "Prob_High", "Prob_Low", "Result_High", "Result_Low"]
    if len(df) == 0:
        raise ValueError("Add at least one option.")

    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    if df[cols].isnull().any().any():
        raise ValueError("All values must be numbers (no empty cells).")

    prob_sum = df["Prob_High"] + df["Prob_Low"]
    if not ((prob_sum - 1).abs() < 1e-6).all():
        raise ValueError("Prob_High + Prob_Low must equal 1 for every option.")

    df["EV"] = df["Prob_High"] * df["Result_High"] + df["Prob_Low"] * df["Result_Low"]
    df["Net_Gain"] = df["EV"] - df["Cost"]

    # Do Nothing option (Net Gain = 0)
    do_nothing = pd.DataFrame({
        "Option": ["Do Nothing"],
        "Cost": [0], "Prob_High": [0], "Prob_Low": [0],
        "Result_High": [0], "Result_Low": [0],
        "EV": [0], "Net_Gain": [0],
    })
    result = pd.concat([df, do_nothing], ignore_index=True)
    result = result.sort_values("Net_Gain", ascending=False).reset_index(drop=True)

    best_option = result.loc[0, "Option"]
    return result, best_option