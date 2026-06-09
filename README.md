# Market Basket Analysis Toolkit 🛒

An interactive e-commerce and retail analytics dashboard powered by a custom, in-memory **pure-Python implementation of the Apriori association rules mining algorithm**. It enables users to profile transactions, mine association rules, analyze rule strengths, and simulate real-time cross-sell product recommendations.

Built as part of the **Level 2 - Public Utility Projects Portfolio**.

---

## 🚀 Key Features

1. **Synthetic Transaction Basket Generator**
   * Programmatically creates 520+ customer transaction baskets with realistic purchase affinities (e.g. Bread + Butter + Milk, Beer + Chips, Diapers + Beer).
   * Renders sortable transaction logs and details alongside a horizontal Plotly bar chart mapping item checkout frequencies.

2. **In-Memory Pure-Python Apriori Miner**
   * Custom implementation of the Apriori search algorithm that finds frequent itemsets by pruning candidates using support thresholds.
   * Mines association rules by calculating mathematical parameters in real-time: **Support**, **Confidence**, and **Lift**.
   * Features interactive sliders to tweak Support, Confidence, and Lift thresholds dynamically.

3. **Rules Visualization spreads**
   * **Rules Scatter Map**: Plots rules by Support (X-axis) vs. Confidence (Y-axis) with bubble size and color gradients mapped to Lift values, allowing recruiters to isolate high-value rules instantly.
   * **Top Rules Bar Chart**: Grouped bar chart highlighting the top 10 rules ranked by Lift multiplier.

4. **Product Checkout Recommender Sandbox**
   * Interactive simulator cart where users add products (Milk, Beer, Diapers, Apples, etc.) to a virtual basket.
   * Scans mined rules in real-time to render **Suggested Cross-Sells** with confidence progress bars, lift scores, and antecedent triggers.
   * Features quick-load template baskets (e.g. "Breakfast Cart", "Dad Shopping Cart", "Healthy Diet Cart") to test the recommendation engine instantly.

---

## 📂 Repository Structure

```directory
market-basket-toolkit/
├── streamlit_app.py          # Main entrypoint, transaction logs tables, and catalog bar plots
├── requirements.txt          # Python dependencies
├── LICENSE                   # MIT License
├── README.md                 # Project documentation
├── pages/
│   ├── 1_🕸️_Association_Rules.py       # Apriori sliders, rules lists, and Plotly scatter plots
│   └── 2_🔮_Product_Recommender.py     # Shopping cart simulator & real-time recommendation engines
└── utils/
    ├── __init__.py           # Package initializer
    ├── apriori_engine.py     # Transaction generators, Apriori searches, and cross-sell triggers
    └── styles.py             # Amber/gold glassmorphic CSS rules & layout cards
```

---

## 🛠️ Setup & Local Installation

### Prerequisites
Make sure Python 3.9+ is installed on your system.

### 1. Clone the Repository
```bash
git clone https://github.com/atmojof/market-basket-toolkit.git
cd market-basket-toolkit
```

### 2. Set Up Virtual Environment & Dependencies
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Run the Streamlit Application
```bash
streamlit run streamlit_app.py
```

The application will launch in your default web browser (typically at `http://localhost:8501`).

---

## ⚡ Tech Stack & Architecture

* **Frontend & Dashboard**: [Streamlit](https://streamlit.io/)
* **Plotting**: [Plotly Express & Graph Objects](https://plotly.com/python/)
* **Algorithm**: Custom pure-Python Apriori association rules algorithm (zero external dependencies).
* **Data Processing**: Pandas and NumPy.

---

## 🎯 Recruiter Highlights

* **Pure Algorithmic Implementation**: Demonstrates strong algorithmic knowledge and software design by writing the Apriori itemset join and prune logic from scratch, rather than importing a pre-built ML library.
* **Real-Time Recommendation Loop**: Runs rule evaluation on-the-fly inside Streamlit's event loops, delivering recommendations in sub-milliseconds.
* **Session Parameter Syncing**: Seamlessly passes mined rules and active thresholds between subpages using Streamlit's `st.session_state` storage cache.

---

**Candidate:** FIRMAN (Analytics Engineer / Data Scientist)  
**Project Link:** [https://github.com/atmojof/market-basket-toolkit](https://github.com/atmojof/market-basket-toolkit)
