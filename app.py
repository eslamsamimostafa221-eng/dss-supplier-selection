from html import escape

import pandas as pd
import streamlit as st

from methods import best, decision_analysis, decision_matrix

CRITERIA = ["Cost", "Quality", "Delivery_Days", "Risk"]
COST_CRITERIA = ["Cost", "Delivery_Days", "Risk"]
STATES = ["Low_Demand", "Medium_Demand", "High_Demand"]

st.set_page_config(page_title="Supplier Selection DSS", page_icon="📦", layout="wide")
st.markdown("""<style>
.block-container {max-width: 1250px; padding-top: 3rem;}
.card {background:#fff; border:1px solid #e5e7eb; border-radius:14px; padding:16px; margin-bottom:10px;}
.winner {background:linear-gradient(135deg,#ecfdf5,#eff6ff);}
.tag {color:#0f766e; font-size:.8rem; font-weight:700;}
.name {font-size:1.6rem; font-weight:800;}
.row {display:flex; justify-content:space-between; font-weight:600;}
.bar {background:#e5e7eb; border-radius:9px; height:8px; margin-top:8px;}
.fill {background:linear-gradient(90deg,#0ea5e9,#0f766e); border-radius:9px; height:8px;}
</style>""", unsafe_allow_html=True)


def result_cards(values, label, reason, fmt):
    """Winner card followed by the ranking with bars."""
    ranked = values.sort_values(ascending=False)
    st.markdown(f'<div class="card winner"><div class="tag">🏆 BEST CHOICE · {label}</div>'
                f'<div class="name">{escape(best(values))}</div><div>{escape(reason)}</div></div>',
                unsafe_allow_html=True)
    top = ranked.iloc[0]
    for i, (name, value) in enumerate(ranked.items(), 1):
        width = max(value / top * 100, 0) if top > 0 else 0
        st.markdown(f'<div class="card"><div class="row"><span>#{i} {escape(name)}</span>'
                    f'<span>{fmt(value)}</span></div><div class="bar">'
                    f'<div class="fill" style="width:{width:.1f}%"></div></div></div>',
                    unsafe_allow_html=True)


st.title("📦 Make the Best Supplier Decision")
st.caption("Decision Matrix and Decision Analysis (Uncertainty & Risk)")
left, right = st.columns([3, 2], gap="large")

with left:
    with st.container(border=True):
        st.subheader("A. What do you want to decide?")
        company = st.text_input("Company name", "Demo Company")
        problem = st.text_input("Business problem", "Select the best raw material supplier")
    with st.container(border=True):
        st.subheader("B. Your data")
        st.caption("Sample data is hypothetical. Edit, add or delete suppliers. "
                   "Demand columns are expected profit.")
        data = st.data_editor(pd.read_csv("data/suppliers.csv"), num_rows="dynamic", width="stretch")
    with st.container(border=True):
        st.subheader("C. What matters most?")
        st.write("Criteria weights")
        weights = {c: st.slider(c.replace("_", " "), 0, 100, w)
                   for c, w in zip(CRITERIA, [35, 30, 20, 15])}
        st.write("Demand probabilities (must add up to 1)")
        probabilities = {s: col.number_input(s.replace("_", " "), 0.0, 1.0, p) for s, col, p in
                         zip(STATES, st.columns(3), [0.3, 0.5, 0.2])}
        clicked = st.button("Calculate", type="primary", width="stretch")

# Results stay on screen only while the inputs are unchanged.
signature = repr((data.to_dict(), weights, probabilities))
names = data["Supplier"].fillna("").astype(str).str.strip()
error = None
if len(data) < 2 or data[CRITERIA + STATES].isna().any().any():
    error = "Enter at least 2 suppliers and fill every cell."
elif (names == "").any() or names.duplicated().any():
    error = "Supplier names must be filled and unique."
elif (data[CRITERIA] <= 0).any().any():
    error = "Criteria values must be greater than zero."
elif sum(weights.values()) == 0:
    error = "At least one weight must be greater than zero."
elif abs(sum(probabilities.values()) - 1) > 0.001:
    error = "Probabilities must add up to 1."
if clicked and not error:
    st.session_state.calculated = signature

with right:
    st.subheader("D. Result")
    if error:
        st.error(error)
    elif st.session_state.get("calculated") != signature:
        st.info("Press Calculate to see the ranking.")
    else:
        table = data.set_index(names)
        normalized, score = decision_matrix(table, weights, COST_CRITERIA)
        regret, summary = decision_analysis(table[STATES], probabilities)
        emv = summary["EMV"]
        by_score, by_emv = best(score), best(emv)
        if by_score == by_emv:
            st.success(f"{company}: both methods recommend {by_score}.")
        else:
            st.warning(f"{company}: the methods differ. Decision Matrix picks {by_score} "
                       f"(several criteria), EMV picks {by_emv} (expected profit only).")
        matrix_tab, risk_tab = st.tabs(["Decision Matrix", "Uncertainty & Risk"])
        with matrix_tab:
            result_cards(score, "DECISION MATRIX", "Highest weighted score across all criteria.",
                         lambda v: f"{v:.1%}")
            with st.expander("Show calculations"):
                st.write("Normalized values")
                st.dataframe(normalized.round(3))
                st.write("Weighted score")
                st.dataframe(score.round(3).rename("Score"))
        with risk_tab:
            result_cards(emv, "EMV", "Highest expected profit given the demand probabilities.",
                         lambda v: f"{v:,.0f}")
            st.markdown(f"- Maximax: **{best(summary['Maximax'])}**\n"
                        f"- Maximin: **{best(summary['Maximin'])}**\n"
                        f"- Minimax Regret: **{best(summary['Max_Regret'], lowest=True)}**")
            with st.expander("Show calculations"):
                st.write("Regret table")
                st.dataframe(regret)
                st.write("Criteria results")
                st.dataframe(summary)
