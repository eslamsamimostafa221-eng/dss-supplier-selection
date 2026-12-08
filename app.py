import pandas as pd
import streamlit as st

from methods import best, decision_analysis, decision_matrix

CRITERIA = ["Cost", "Quality", "Delivery_Days", "Risk"]
COST_CRITERIA = ["Cost", "Delivery_Days", "Risk"]
STATES = ["Low_Demand", "Medium_Demand", "High_Demand"]

st.set_page_config(page_title="Supplier Selection DSS", layout="wide")
st.title("Supplier Selection DSS")

st.header("A. Problem Definition")
company = st.text_input("Company name", "Demo Company")
problem = st.text_area("Business problem", "Select the best raw material supplier")

st.header("B. Data Input")
st.caption("Sample data is hypothetical. Edit, add or delete suppliers. "
           "Demand columns are expected profit in each case.")
data = st.data_editor(pd.read_csv("data/suppliers.csv"), num_rows="dynamic", width="stretch")

st.subheader("Criteria weights (Decision Matrix)")
weights = {c: col.number_input(c, 0.0, 100.0, w) for c, col, w in
           zip(CRITERIA, st.columns(4), [35.0, 30.0, 20.0, 15.0])}

st.subheader("Demand probabilities (EMV)")
probabilities = {s: col.number_input(s, 0.0, 1.0, p) for s, col, p in
                 zip(STATES, st.columns(3), [0.3, 0.5, 0.2])}

st.header("C. Apply Decision Techniques")
if st.button("Calculate", type="primary"):
    names = data["Supplier"].fillna("").astype(str).str.strip()
    if len(data) < 2 or data[CRITERIA + STATES].isna().any().any():
        st.error("Enter at least 2 suppliers and fill every cell.")
    elif (names == "").any() or names.duplicated().any():
        st.error("Supplier names must be filled and unique.")
    elif (data[CRITERIA] <= 0).any().any():
        st.error("Criteria values must be greater than zero.")
    elif sum(weights.values()) == 0:
        st.error("At least one weight must be greater than zero.")
    elif abs(sum(probabilities.values()) - 1) > 0.001:
        st.error("Probabilities must add up to 1.")
    else:
        table = data.set_index(names)
        normalized, score = decision_matrix(table, weights, COST_CRITERIA)
        regret, summary = decision_analysis(table[STATES], probabilities)

        st.header("D. Results & Recommendation")
        st.subheader("1. Decision Matrix")
        st.write("Normalized values")
        st.dataframe(normalized.round(3))
        st.write("Ranking")
        st.dataframe(score.sort_values(ascending=False).round(3).rename("Score"))
        st.bar_chart(score)

        st.subheader("2. Uncertainty & Risk")
        st.write("Regret table")
        st.dataframe(regret)
        st.write("Criteria results (ranked by EMV)")
        st.dataframe(summary.sort_values("EMV", ascending=False))
        st.bar_chart(summary["EMV"])
        st.write(f"- Maximax: **{best(summary['Maximax'])}**\n"
                 f"- Maximin: **{best(summary['Maximin'])}**\n"
                 f"- Minimax Regret: **{best(summary['Max_Regret'], lowest=True)}**\n"
                 f"- EMV: **{best(summary['EMV'])}**")

        st.subheader("Comparison and recommendation")
        by_score, by_emv = best(score), best(summary["EMV"])
        if by_score == by_emv:
            st.success(f"{company}: both methods recommend {by_score}. It has the highest "
                       "weighted score and the highest expected profit.")
        else:
            st.warning(f"{company}: Decision Matrix recommends {by_score}, EMV recommends "
                       f"{by_emv}. The first weighs several criteria; the second looks only "
                       "at profit under uncertain demand.")
