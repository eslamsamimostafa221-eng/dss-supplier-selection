"""Decision Matrix and Decision Analysis (Uncertainty & Risk)."""
import pandas as pd


def decision_matrix(data, weights, cost_criteria):
    """Normalize (cost: min/x, benefit: x/max), then take the weighted sum."""
    total = sum(weights.values())
    normalized = pd.DataFrame(index=data.index)
    for c in weights:
        x = data[c]
        normalized[c] = x.min() / x if c in cost_criteria else x / x.max()
    score = sum(normalized[c] * (weights[c] / total) for c in weights)
    return normalized, score


def decision_analysis(payoffs, probabilities):
    """Payoffs are profits: higher is better."""
    regret = payoffs.max() - payoffs
    summary = pd.DataFrame({
        "Maximax": payoffs.max(axis=1),
        "Maximin": payoffs.min(axis=1),
        "Max_Regret": regret.max(axis=1),
        "EMV": sum(payoffs[s] * p for s, p in probabilities.items()),
    })
    return regret, summary


def best(series, lowest=False):
    """All alternatives sharing the best value (handles ties)."""
    target = series.min() if lowest else series.max()
    return ", ".join(series[(series - target).abs() < 1e-9].index)
