import streamlit as st
import pandas as pd
import numpy as np
import os
import sys
import plotly.graph_objects as go

# Add directory to path to allow importing utils correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.styles import apply_custom_css, kpi_card
from utils.apriori_engine import generate_transaction_logs, CATALOG

# 1. Config Page
st.set_page_config(
    page_title="Market Basket Analysis Toolkit",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Apply styling
apply_custom_css()

# 3. Main header
st.markdown('<div class="gradient-header">Market Basket Analysis Toolkit</div>', unsafe_allow_html=True)
st.write(
    "Discover product associations, evaluate transaction basket affinities, and "
    "simulate real-time item cross-selling recommendations. Navigate using the sidebar."
)

# Sidebar profile details
st.sidebar.markdown("### 👤 Candidate Profile")
st.sidebar.markdown("**Name:** FIRMAN")
st.sidebar.markdown("**Role:** Analytics Engineer / Data Scientist")
st.sidebar.markdown("[GitHub Profile](https://github.com/atmojof)")

# 4. Data Ingestion
st.sidebar.markdown("### 🗂️ Data Ingestion")
data_source = st.sidebar.radio(
    "Select Transaction Source:",
    ["Use Synthesized Retail Baskets", "Upload Custom Transactions CSV"]
)

transactions_list = []
if data_source == "Use Synthesized Retail Baskets":
    transactions_list = generate_transaction_logs(520)
    st.info("💡 Loaded a synthesized retail database containing 520 customer checkout baskets.")
else:
    uploaded_file = st.sidebar.file_uploader("Upload CSV:", type=["csv"])
    if uploaded_file is not None:
        try:
            df_raw = pd.read_csv(uploaded_file)
            
            # Support both format: (basket_id, item) and (comma-separated items per row)
            if "basket_id" in df_raw.columns and "item" in df_raw.columns:
                # Group by basket_id
                grouped = df_raw.groupby("basket_id")["item"].apply(set).tolist()
                transactions_list = grouped
            elif "items" in df_raw.columns:
                transactions_list = [set(str(x).split(",")) for x in df_raw["items"]]
            else:
                # Fallback: assume each row represents one transaction list of comma-separated columns
                transactions_list = [set(row.dropna().astype(str)) for _, row in df_raw.iterrows()]
                
            st.success(f"Ingested {uploaded_file.name} successfully with {len(transactions_list)} baskets!")
        except Exception as e:
            st.error(f"Error parsing CSV: {e}")
            df_raw = pd.DataFrame()
    else:
        st.warning("Please upload a CSV file in the sidebar. Falling back to synthesized retail baskets.")
        transactions_list = generate_transaction_logs(520)

if transactions_list:
    # Save transactions list to session state so subpages can access it
    st.session_state["transactions_list"] = transactions_list
    
    # Calculate unique catalog items and stats
    flat_items = [item for trans in transactions_list for item in trans]
    unique_items = sorted(list(set(flat_items)))
    avg_basket_size = len(flat_items) / len(transactions_list)
    
    # 5. Sidebar Filters Console
    st.sidebar.markdown("### 🛠️ Filter Baskets")
    search_item = st.sidebar.text_input("Search catalog product:", value="")
    
    selected_items_filter = st.sidebar.multiselect(
        "Baskets containing items:",
        options=unique_items,
        default=[]
    )
    
    # Filter transactions for display
    filtered_indices = []
    for idx, trans in enumerate(transactions_list):
        # Check search term
        if search_item and not any(search_item.lower() in item.lower() for item in trans):
            continue
        # Check multiselect items (all selected items must be present in transaction)
        if selected_items_filter and not all(item in trans for item in selected_items_filter):
            continue
        filtered_indices.append(idx)
        
    # 6. Render Summary KPI Cards
    st.markdown('<div class="gradient-subheader">Retail Overview & Transaction Logs</div>', unsafe_allow_html=True)
    
    col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
    with col_kpi1:
        kpi_card("Sales Transactions", f"{len(filtered_indices)} / {len(transactions_list)}", "Matched Baskets")
    with col_kpi2:
        kpi_card("Unique Catalog Products", f"{len(unique_items)} Items", "Catalog Inventory Size")
    with col_kpi3:
        kpi_card("Average Basket Size", f"{avg_basket_size:.2f} items", "Per Checkout Ticket")
        
    st.markdown("---")
    
    # 7. Main Table & Frequency plot splits
    col_grid, col_freq = st.columns([1, 1])
    
    with col_grid:
        st.write("### 🔍 Sales Transaction Baskets")
        
        # Format dataset for Streamlit Dataframe display
        display_records = []
        for idx in filtered_indices:
            trans = transactions_list[idx]
            display_records.append({
                "Basket ID": f"TX-{idx+1:04d}",
                "Basket Size": len(trans),
                "Items Purchased": ", ".join(sorted(list(trans)))
            })
            
        df_display = pd.DataFrame(display_records)
        
        if df_display.empty:
            st.write("No transactions match the current filter criteria.")
        else:
            st.dataframe(df_display, use_container_width=True, hide_index=True)
            
    with col_freq:
        st.write("### 📊 Product Purchase Frequencies")
        
        # Calculate item purchase counts
        item_counts = pd.Series(flat_items).value_counts().reset_index()
        item_counts.columns = ["Product", "Frequency"]
        item_counts = item_counts.sort_values("Frequency", ascending=True)
        
        fig_bar = go.Figure(go.Bar(
            x=item_counts["Frequency"],
            y=item_counts["Product"],
            orientation='h',
            marker_color="rgba(243, 156, 18, 0.85)",
            marker_line=dict(color="#f39c12", width=1)
        ))
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#ffffff",
            height=460,
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Purchase Count"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        
    st.markdown("---")
    st.markdown("""
    ### 🎯 Recruiter Highlights
    * **Programmatic Transaction Seeds**: Generates co-occurrence clusters based on retail statistics (including the diapers-and-beer case).
    * **Zero-install Footprint**: Prepares all data-profile metrics in-memory, accelerating dashboard responsiveness.
    * **State Conservation**: Saves transaction lists in `st.session_state` to share with subpages.
    """)
