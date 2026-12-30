import pandas as pd
import streamlit as st

st.set_page_config(page_title="Alert Triage", layout="wide")
alerts = pd.read_csv("alerts.csv")
runs = pd.read_csv("runs.csv")
groups = pd.read_csv("groups.csv")

st.title("Which security alerts are real attacks?")
st.write("The AI reads each new alert and puts the most dangerous ones first.")
queue_tab, result_tab, about_tab = st.tabs(["Alert queue", "Does it work?", "About"])

with queue_tab:
    left, right = st.columns(2)
    company = left.selectbox("Company", ["All 20 companies"] + sorted(alerts["company"].unique()))
    data = alerts if company.startswith("All") else alerts[alerts["company"] == company]
    n = right.slider("How many alerts can the team check?", 5, min(500, len(data)), min(50, len(data)))

    ranked = data.sort_values("chance", ascending=False).head(n)
    by_time = data.sort_values("time").head(n)
    attack = "TruePositive"
    a, b, c = st.columns(3)
    a.metric("Real attacks found with the AI order", int((ranked["grade"] == attack).sum()))
    b.metric("Found when checking the oldest first", int((by_time["grade"] == attack).sum()))
    c.metric("Real attacks in the whole list", int((data["grade"] == attack).sum()))

    show = st.checkbox("Show the true grade given by the security staff")
    names = {"incident": "Incident", "company": "Company", "time": "Time", "category": "Category",
             "chance": "Chance of real attack", "why": "What pushed the score up", "grade": "True grade"}
    cols = list(names) if show else [k for k in names if k != "grade"]
    st.dataframe(ranked[cols].rename(columns=names), hide_index=True, width="stretch",
        column_config={"Chance of real attack": st.column_config.ProgressColumn(
            format="%.0f%%", min_value=0, max_value=100)})

with result_tab:
    st.subheader("Average of five runs")
    st.dataframe(runs, hide_index=True)
    st.write("The best simple rule scores 0.900 (macro F1) for known companies and 0.487 for new companies. "
             "The AI is better for known companies, but it is not reliable for new ones.")
    st.subheader("Real attacks missed in each type of company")
    st.bar_chart(groups.set_index("Group")[["Missed by rule", "Missed by AI"]], stack=False, horizontal=True)
    st.dataframe(groups, hide_index=True)

with about_tab:
    st.write("This demo shows past test incidents from 20 example companies. It does not receive live alerts.")
    st.write("Companies with a mix of attacks and other alerts were chosen, so these numbers are for "
             "demonstration. The full results are in the tab called Does it work?")
    st.write("The AI can miss real attacks. A person must always make the final decision.")
    st.markdown("Data: [Microsoft Security Incident Prediction (GUIDE)]"
                "(https://www.kaggle.com/datasets/Microsoft/microsoft-security-incident-prediction), "
                "CDLA-Permissive-2.0 licence.")
