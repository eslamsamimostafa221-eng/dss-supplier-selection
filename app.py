import json
from html import escape

import pandas as pd
import streamlit as st

from methods import decision_matrix, decision_tree

st.set_page_config(page_title="Hospital Branch DSS", page_icon="🏥", layout="wide")
st.markdown("""<style>
header[data-testid="stHeader"] {display:none;}
.block-container {max-width:1180px; padding-top:1rem;}
.nav {display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;
      background:#fff; border-radius:12px; padding:12px 20px;}
.logo {background:#1d4ed8; color:#fff; border-radius:9px; padding:6px 11px; margin-right:10px;}
.nav a {color:#4b5563; text-decoration:none; margin-left:24px; font-weight:600;}
.card {background:#fff; border:1px solid #e5e7eb; border-radius:14px; padding:14px 18px; margin-bottom:10px; color:#111827;}
.winner {background:linear-gradient(135deg,#fff7ed,#eff6ff);}
.pill {display:inline-block; background:#ffedd5; color:#c2410c; border-radius:20px; padding:4px 14px; font-weight:700;}
.big {font-size:1.7rem; font-weight:800; margin:8px 0;}
.why {background:#fff1e7; border-left:4px solid #fdba74; border-radius:8px; padding:10px 14px;}
.row {display:flex; justify-content:space-between; font-weight:700;}
.bar {background:#e5e7eb; border-radius:9px; height:8px; margin-top:10px;}
.fill {background:linear-gradient(90deg,#0ea5e9,#ea580c); border-radius:9px; height:8px;}
</style>""", unsafe_allow_html=True)

st.markdown('<div class="nav"><b><span class="logo">H</span>Hospital DSS</b><span>'
            '<a href="#decide">Home</a><a href="#details">Calculations</a>'
            '<a href="#charts">Charts</a></span></div>', unsafe_allow_html=True)

# Sample data from the CSV files
matrix_file = pd.read_csv("data/decision_matrix.csv")
tree_file = pd.read_csv("data/decision_tree.csv").set_index("Option")
sample_sites = list(tree_file.index)
criteria = list(matrix_file["Criteria"])

st.header("Make the best decision for the new branch", anchor="decide")
st.caption("Compare locations and find out where the hospital should open.")
left, right = st.columns([3, 2], gap="large")

with left, st.container(border=True):
    st.subheader("What do you want to decide?")
    company = st.text_input("Hospital name", "Demo Hospital")
    problem = st.text_input("Problem", "Where should we open a new branch?")

    count = int(st.number_input("Number of locations", 2, 6, len(sample_sites)))
    sites = []
    for i, col in enumerate(st.columns(count)):
        default = sample_sites[i] if i < len(sample_sites) else f"Location {i + 1}"
        sites.append(col.text_input(f"Location {i + 1}", default, key=f"name{i}").strip())

    st.markdown("**How important is each criterion?** (1 to 5)")
    weights = [st.slider(c, 1, 5, int(w), key=f"w{c}")
               for c, w in zip(criteria, matrix_file["Weight"])]

    st.markdown("**Data for each location**")
    st.caption("Scores go from 1 to 5, and 5 is best (for Cost and Risk, 5 means lowest).")
    scores, tree_rows = [], []
    for i, tab in enumerate(st.tabs([s or f"Location {j + 1}" for j, s in enumerate(sites)])):
        known = i < len(sample_sites)
        with tab:
            scores.append([col.number_input(c, 1, 5, int(matrix_file[sample_sites[i]][j]) if known else 3,
                                            key=f"s{i}{c}")
                           for j, (c, col) in enumerate(zip(criteria, st.columns(len(criteria))))])
            d = tree_file.iloc[i] if known else pd.Series(
                {"Cost": 100, "Prob_High": 0.5, "Result_High": 200, "Result_Low": 100})
            a, b, c, e = st.columns(4)
            cost = a.number_input("Opening cost", value=float(d["Cost"]), min_value=0.0, key=f"cost{i}")
            p = b.number_input("P(high demand)", 0.0, 1.0, float(d["Prob_High"]), key=f"p{i}")
            high = c.number_input("Profit if high", value=float(d["Result_High"]), key=f"hi{i}")
            low = e.number_input("Profit if low", value=float(d["Result_Low"]), key=f"lo{i}")
            st.caption(f"P(low demand) = {1 - p:.2f}")
            tree_rows.append([sites[i], cost, p, 1 - p, high, low])
    clicked = st.button("Calculate", type="primary", width="stretch")

# Results stay on screen only while the inputs are unchanged
signature = repr((sites, weights, scores, tree_rows))
error = None
if "" in sites or len(set(sites)) != len(sites):
    error = "Location names must be filled and different."
elif {"Criteria", "Weight", "Do Nothing"} & set(sites):
    error = "Choose another location name."
if clicked and not error:
    st.session_state.done = signature
ready = not error and st.session_state.get("done") == signature


def show_ranking(values, reason, fmt):
    ranked = values.sort_values(ascending=False)
    best = ranked.index[0]
    st.markdown(f'<div class="card winner"><span class="pill">🏆 Best choice</span>'
                f'<div class="big">{escape(best)}</div><div class="why">📌 {escape(reason)}</div></div>',
                unsafe_allow_html=True)
    top = max(ranked.max(), 1e-9)
    for n, (name, value) in enumerate(ranked.items(), 1):
        st.markdown(f'<div class="card"><div class="row"><span>#{n} {escape(name)}</span>'
                    f'<span>{fmt(value)}</span></div><div class="bar"><div class="fill" '
                    f'style="width:{max(value / top * 100, 0):.1f}%"></div></div></div>',
                    unsafe_allow_html=True)


if ready:
    matrix_input = pd.DataFrame({"Criteria": criteria, "Weight": weights,
                                 **{s: scores[i] for i, s in enumerate(sites)}})
    weighted, totals, matrix_best = decision_matrix(matrix_input)
    percent = totals / (5 * sum(weights)) * 100
    tree, tree_best = decision_tree(pd.DataFrame(
        tree_rows, columns=["Option", "Cost", "Prob_High", "Prob_Low", "Result_High", "Result_Low"]))
    net = tree.set_index("Option")["Net_Gain"]

    # Explanation: the most important criteria where the winner is at least as good as all others
    strong = matrix_input[matrix_input[matrix_best] >= matrix_input[sites].max(axis=1)]
    strong = strong.sort_values("Weight", ascending=False)["Criteria"].head(3)
    matrix_reason = f"{matrix_best} has the highest weighted total ({totals.iloc[0]:g})."
    if len(strong):
        matrix_reason += f" It is among the best in {', '.join(strong)}."
    if tree_best == "Do Nothing":
        tree_reason = "No location has a positive net gain, so it is better not to open."
    else:
        row = tree.set_index("Option").loc[tree_best]
        tree_reason = (f"Expected profit {row['EV']:,.1f} minus cost {row['Cost']:,.0f} "
                       f"gives the highest net gain: {row['Net_Gain']:,.1f}.")

with right, st.container(border=True):
    st.subheader("Result")
    if error:
        st.error(error)
    elif not ready:
        st.info("Press Calculate to see the ranking.")
    else:
        if matrix_best == tree_best:
            st.success(f"Both methods recommend {matrix_best} for {company}.")
        else:
            st.warning(f"Decision Matrix picks {matrix_best}, Decision Tree picks {tree_best}.")
        t1, t2 = st.tabs(["Decision Matrix", "Decision Tree"])
        with t1:
            show_ranking(percent, matrix_reason, lambda v: f"{v:.1f}%")
        with t2:
            show_ranking(net, tree_reason, lambda v: f"{v:,.1f}")

if ready:
    st.header("Calculations", anchor="details")
    st.markdown("**Decision Matrix:** score × weight")
    st.dataframe(weighted, hide_index=True)
    st.markdown("**Decision Tree:** EV = Σ(probability × profit), net gain = EV − cost")
    st.dataframe(tree, hide_index=True)

    st.header("Charts", anchor="charts")
    a, b = st.columns(2)
    a.markdown("**Matrix score (%)**")
    a.bar_chart(percent)
    b.markdown("**Tree net gain**")
    b.bar_chart(net)

    q = lambda t: json.dumps(t, ensure_ascii=False)
    lines = ['digraph { rankdir=LR; node [shape=box]; root [label="New branch"];']
    for i, (name, cost, p_high, p_low, high, low) in enumerate(tree_rows):
        color = "#ea580c" if name == tree_best else "gray"
        ev = p_high * high + p_low * low
        lines += [f'n{i} [shape=ellipse, color="{color}", label={q(f"EV = {ev:,.1f}")}];',
                  f'root -> n{i} [color="{color}", label={q(f"{name} (cost {cost:,.0f})")}];',
                  f'h{i} [label={q(f"{high:,.0f}")}]; l{i} [label={q(f"{low:,.0f}")}];',
                  f'n{i} -> h{i} [label={q(f"High {p_high:.2f}")}];',
                  f'n{i} -> l{i} [label={q(f"Low {p_low:.2f}")}];']
    color = "#ea580c" if tree_best == "Do Nothing" else "gray"
    lines += [f'none [label="0"]; root -> none [color="{color}", label="Do Nothing"];', "}"]
    st.graphviz_chart("\n".join(lines), width="stretch")
