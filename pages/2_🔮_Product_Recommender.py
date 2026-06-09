import streamlit as st
import pandas as pd
import numpy as np
import os
import sys

# Add directory to path to allow importing utils correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.styles import apply_custom_css, kpi_card
from utils.apriori_engine import generate_transaction_logs, run_apriori, generate_association_rules, recommend_items, CATALOG

apply_custom_css()

st.markdown('<div class="gradient-header">Checkout Cross-Sell Recommender</div>', unsafe_allow_html=True)
st.write(
    "Simulate a customer checkout cart. As items are added, our recommendation engine "
    "scans mined association rules in real-time to suggest the most statistically probable add-on items."
)

# Fallback: check session state and populate if needed
if "transactions_list" not in st.session_state:
    st.session_state["transactions_list"] = generate_transaction_logs(520)

if "mined_rules" not in st.session_state:
    # Generate default rules list (support=0.04, confidence=0.35, lift=1.2)
    frequent_itemsets = run_apriori(st.session_state["transactions_list"], 0.04)
    st.session_state["mined_rules"] = generate_association_rules(frequent_itemsets, 0.35)
    st.session_state["min_support"] = 0.04
    st.session_state["min_confidence"] = 0.35
    st.session_state["min_lift"] = 1.2

transactions_list = st.session_state["transactions_list"]
rules = st.session_state["mined_rules"]

# Sidebar profile details
st.sidebar.markdown("### 👤 Candidate Profile")
st.sidebar.markdown("**Name:** FIRMAN")
st.sidebar.markdown("**Role:** Analytics Engineer / Data Scientist")
st.sidebar.markdown("[GitHub Profile](https://github.com/atmojof)")

if not transactions_list:
    st.warning("⚠️ No transactions database found. Ingest data on the home page.")
else:
    # Layout split: Cart on the left, Recommendations on the right
    col_cart, col_recs = st.columns([1, 1])
    
    with col_cart:
        st.markdown("#### 🛒 Customer Shopping Cart")
        st.write("Construct a cart manually or click a quick-load template basket below:")
        
        # Quick-load buttons
        col_btn1, col_btn2 = st.columns(2)
        col_btn3, col_btn4 = st.columns(2)
        
        # Set session state defaults for item selection
        if "cart_items" not in st.session_state:
            st.session_state["cart_items"] = []
            
        with col_btn1:
            if st.button("🍞 Breakfast Cart"):
                st.session_state["cart_items"] = ["Bread", "Butter"]
        with col_btn2:
            if st.button("👶 Dad Shopping Cart"):
                st.session_state["cart_items"] = ["Diapers"]
        with col_btn3:
            if st.button("☕ Morning Coffee Cart"):
                st.session_state["cart_items"] = ["Coffee"]
        with col_btn4:
            if st.button("🥗 Healthy Diet Cart"):
                st.session_state["cart_items"] = ["Apples", "Bananas"]
                
        # Multiselect cart input
        cart_select = st.multiselect(
            "Select items in cart:",
            options=sorted(CATALOG),
            key="cart_selector",
            default=st.session_state["cart_items"]
        )
        
        # Synch state on manual selector changes
        st.session_state["cart_items"] = cart_select
        
    with col_recs:
        st.markdown("#### 🔮 Suggested Cross-Sells (Top Recommendations)")
        
        if not cart_select:
            st.info("Your shopping cart is empty. Add items to trigger association rule recommendations.")
        else:
            # Run recommender engine
            recs = recommend_items(rules, set(cart_select), top_n=3)
            
            if not recs:
                st.info(
                    "No product recommendations found matching the items in your cart. "
                    "This means no mined rules contain your items as triggers. "
                    "Try reducing the Support/Confidence parameters on the Association Rules page."
                )
            else:
                for idx, rec in enumerate(recs):
                    item_name = rec["item"]
                    confidence_val = rec["confidence"] * 100
                    lift_val = rec["lift"]
                    trigger_str = rec["trigger"]
                    
                    st.markdown(f"""
                        <div class="card-container" style="border-left: 4px solid #f39c12; padding: 16px; margin-bottom: 12px;">
                            <div style="display:flex; justify-content:space-between; align-items:center;">
                                <strong style="font-size:1.2rem; color:#ffffff;">{idx+1}. {item_name}</strong>
                                <span class="tag" style="font-size:0.85rem; padding: 4px 10px;">{lift_val:.2f}x Lift</span>
                            </div>
                            <div style="font-size:0.9rem; color:#8892b0; margin-top:4px;">
                                Triggered by: <strong>{trigger_str}</strong>
                            </div>
                            <div style="margin-top:10px; font-size:0.85rem;">
                                Recommendation Confidence: <strong>{confidence_val:.1f}%</strong>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    # Streamlit progress bar representing confidence
                    st.progress(rec["confidence"])
                    
    st.markdown("---")
    
    # 3. Association Rules Educational Explainer
    st.markdown("### 📚 Understanding Market Basket Metrics")
    col_edu1, col_edu2, col_edu3 = st.columns(3)
    
    with col_edu1:
        st.markdown("""
        **Support**  
        $$\\text{Support}(A \\rightarrow C) = P(A \\cap C)$$  
        The fraction of total transactions that contain both items $A$ and $C$ together. High support indicates the product combination is popular across the entire store.
        """)
    with col_edu2:
        st.markdown("""
        **Confidence**  
        $$\\text{Confidence}(A \\rightarrow C) = \\frac{P(A \\cap C)}{P(A)}$$  
        The conditional probability that a customer purchases consequent $C$ given that they have antecedent $A$ in their cart. Measures rule reliability.
        """)
    with col_edu3:
        st.markdown("""
        **Lift**  
        $$\\text{Lift}(A \\rightarrow C) = \\frac{P(A \\cap C)}{P(A) \\cdot P(C)}$$  
        Measures the strength of a rule over random chance. A lift of $2.5\\text{x}$ means the customer is $2.5$ times more likely to purchase $C$ when they buy $A$, compared to their baseline behavior.
        """)
