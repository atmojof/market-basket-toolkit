import streamlit as st

def apply_custom_css():
    """Injects custom CSS to override Streamlit styling and make the UI look premium."""
    st.markdown("""
        <style>
        /* Load Google Font */
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
        
        /* Apply font to Streamlit main elements */
        html, body, [class*="css"], .stMarkdown {
            font-family: 'Outfit', sans-serif;
        }
        
        /* Glassmorphism KPI Card CSS */
        .kpi-card {
            background: rgba(17, 25, 40, 0.75);
            backdrop-filter: blur(12px) saturate(180%);
            -webkit-backdrop-filter: blur(12px) saturate(180%);
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            padding: 20px;
            margin: 8px 0px;
            transition: transform 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275), border-color 0.3s ease, box-shadow 0.3s ease;
        }
        
        .kpi-card:hover {
            transform: translateY(-4px);
            border-color: rgba(243, 156, 18, 0.4);
            box-shadow: 0 10px 25px rgba(243, 156, 18, 0.15);
        }
        
        .kpi-title {
            color: #8892b0;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            font-weight: 600;
        }
        
        .kpi-value {
            color: #ffffff;
            font-size: 2.0rem;
            font-weight: 800;
            margin-top: 4px;
        }
        
        .kpi-delta {
            font-size: 0.8rem;
            margin-top: 4px;
            font-weight: 600;
            display: flex;
            align-items: center;
        }
        
        .delta-positive {
            color: #00e676;
        }
        
        .delta-neutral {
            color: #8892b0;
        }
        
        /* Premium Gradient Header */
        .gradient-header {
            background: linear-gradient(45deg, #f39c12, #f1c40f);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            font-size: 2.5rem;
            margin-bottom: 20px;
        }
        
        .gradient-subheader {
            background: linear-gradient(45deg, #f1c40f, #f39c12);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            font-size: 1.8rem;
            margin-bottom: 10px;
        }
        
        /* Custom card lists */
        .card-container {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 12px;
        }
        
        .tag {
            display: inline-block;
            background: rgba(243, 156, 18, 0.1);
            color: #f1c40f;
            border: 1px solid rgba(243, 156, 18, 0.2);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            margin-right: 6px;
            margin-bottom: 6px;
            font-weight: 600;
        }
        </style>
    """, unsafe_allow_html=True)

def kpi_card(title: str, value: str, delta: str = None, positive: bool = True):
    """Renders a single premium glassmorphic KPI block."""
    delta_class = "delta-positive" if positive else "delta-neutral"
    arrow = "✦" if positive else "•"
    delta_html = f'<div class="kpi-delta {delta_class}">{arrow} {delta}</div>' if delta else ""
    
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
            {delta_html}
        </div>
    """, unsafe_allow_html=True)
