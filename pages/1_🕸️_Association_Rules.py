import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import os
import sys

# Add directory to path to allow importing utils correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.styles import apply_custom_css, kpi_card
from utils.apriori_engine import generate_transaction_logs, run_apriori, generate_association_rules

apply_custom_css()

st.markdown('<div class="gradient-header">Association Rules Miner (Apriori)</div>', unsafe_allow_html=True)
st.write(
    "Fit our in-memory pure-Python Apriori engine, filter rules by support, confidence, and lift, "
    "and inspect the strength of generated affinities using Plotly scatter plots."
)

# Fallback: check session state and populate if needed
if "transactions_list" not in st.session_state:
    st.session_state["transactions_list"] = generate_transaction_logs(520)

transactions_list = st.session_state["transactions_list"]

# Sidebar profile details
st.sidebar.markdown("### 👤 Candidate Profile")
st.sidebar.markdown("**Name:** FIRMAN")
st.sidebar.markdown("**Role:** Analytics Engineer / Data Scientist")
st.sidebar.markdown("[GitHub Profile](https://github.com/atmojof)")

# 1. Sidebar Rules Threshold Controls
st.sidebar.markdown("### 🕸️ Model Parameters")
min_support = st.sidebar.slider(
    "Minimum Support (frequency):",
    min_value=0.01,
    max_value=0.25,
    value=0.04,
    step=0.01,
    help="Minimum fraction of transactions that must contain the itemset."
)

min_confidence = st.sidebar.slider(
    "Minimum Confidence (reliability):",
    min_value=0.10,
    max_value=0.95,
    value=0.35,
    step=0.05,
    help="Probability that the Consequent is purchased given the Antecedent is purchased."
)

min_lift = st.sidebar.slider(
    "Minimum Lift (strength multiplier):",
    min_value=1.0,
    max_value=5.0,
    value=1.2,
    step=0.1,
    help="Strength of the rule relative to random chance. Lift > 1 implies positive correlation."
)

if not transactions_list:
    st.warning("⚠️ No transactions database found. Ingest data on the home page.")
else:
    # 2. Fit Apriori and Generate Rules
    with st.spinner("Executing frequent itemset mining (Apriori)..."):
        frequent_itemsets = run_apriori(transactions_list, min_support)
        raw_rules = generate_association_rules(frequent_itemsets, min_confidence)
        
        # Filter rules by lift
        rules = [r for r in raw_rules if r["lift"] >= min_lift]
        
    # Store rules in session state for the recommender page
    st.session_state["mined_rules"] = rules
    st.session_state["min_support"] = min_support
    st.session_state["min_confidence"] = min_confidence
    st.session_state["min_lift"] = min_lift
    
    # 3. Rules KPI Cards
    total_frequent = len(frequent_itemsets)
    total_rules = len(rules)
    max_lift = max([r["lift"] for r in rules]) if rules else 0.0
    
    col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
    with col_kpi1:
        kpi_card("Frequent Itemsets Found", f"{total_frequent}", f"Support ≥ {min_support:.2f}")
    with col_kpi2:
        kpi_card("Association Rules Mined", f"{total_rules}", f"Confidence ≥ {min_confidence:.2f}")
    with col_kpi3:
        kpi_card("Maximum Rule Lift", f"{max_lift:.2f}x", f"Lift Threshold ≥ {min_lift:.1f}")
        
    st.markdown("---")
    
    if not rules:
        st.info("No association rules found satisfying the current thresholds. Try reducing support or confidence in the sidebar.")
    else:
        # Convert rules to df for easy rendering
        records = []
        for r in rules:
            records.append({
                "Antecedent (If bought)": ", ".join(sorted(list(r["antecedent"]))),
                "Consequent (Then buys)": ", ".join(sorted(list(r["consequent"]))),
                "Support": r["support"],
                "Confidence": r["confidence"],
                "Lift": r["lift"]
            })
        df_rules = pd.DataFrame(records)
        
        # 4. Rules visualization split
        col_table, col_plots = st.columns([5, 4])
        
        with col_table:
            st.markdown("#### 🔍 Mined Association Rules List")
            st.dataframe(
                df_rules,
                use_container_width=True,
                column_config={
                    "Support": st.column_config.NumberColumn("Support", format="%.4f"),
                    "Confidence": st.column_config.NumberColumn("Confidence", format="%.4f"),
                    "Lift": st.column_config.NumberColumn("Lift", format="%.2fx")
                },
                hide_index=True
            )
            
        with col_plots:
            st.markdown("#### 🕸️ Rules Support vs. Confidence Plot")
            st.write("Bubble size represents lift score. High support + high confidence rules are gold standards.")
            
            fig_scatter = px.scatter(
                df_rules,
                x="Support",
                y="Confidence",
                size="Lift",
                color="Lift",
                hover_data=["Antecedent (If bought)", "Consequent (Then buys)"],
                color_continuous_scale="Thermal"
            )
            fig_scatter.update_traces(marker=dict(line=dict(color="#111928", width=1)))
            fig_scatter.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#ffffff",
                height=380,
                margin=dict(l=10, r=10, t=10, b=10),
                xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
            
        st.markdown("---")
        
        # 5. Top Rules Bar Chart
        st.markdown("#### 📶 Top 10 Strongest Rules Mined (by Lift)")
        
        df_top10 = df_rules.sort_values(by="Lift", ascending=True).tail(10)
        df_top10["Rule Label"] = df_top10["Antecedent (If bought)"] + " ➔ " + df_top10["Consequent (Then buys)"]
        
        fig_bar = go.Figure(go.Bar(
            x=df_top10["Lift"],
            y=df_top10["Rule Label"],
            orientation='h',
            marker_color="rgba(243, 156, 18, 0.85)",
            marker_line=dict(color="#f39c12", width=1)
        ))
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#ffffff",
            height=320,
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Lift Multiplier"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
        )
        st.plotly_chart(fig_bar, use_container_width=True)
