import streamlit as st
from api.auth_utils import login_user, signup_user, is_valid_domain, logout_user
import os
from PIL import Image as _PILImage

_BASE = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(_BASE, "assets", "100days logo whte@4x-8.png")

st.set_page_config(
    page_title="100 Days Automation Hub",
    page_icon=LOGO_PATH,
    layout="wide",
    initial_sidebar_state="expanded"
)

# st.logo() needs a PIL Image — a raw path with '@' is misread as a URL credential
_logo_img = _PILImage.open(LOGO_PATH)
st.logo(_logo_img, icon_image=_logo_img)

# Custom CSS for Premium UI/UX
st.markdown("""
    <style>
    /* IBM Plex Sans Import */
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'IBM Plex Sans', sans-serif;
    }

    /* Global Top Padding Reduction */
    .main .block-container {
        padding-top: 1rem !important;
    }

    /* Sidebar logo — compact */
    [data-testid="stLogo"] {
        height: 40px !important;
        width: auto !important;
        display: block !important;
        margin-left: auto !important;
        margin-right: auto !important;
        margin-bottom: 0.5rem !important;
    }
    
    [data-testid="stSidebarNav"] {
        padding-top: 0 !important;
    }

    [data-testid="stSidebar"] {
        min-width: 300px !important;
        max-width: 300px !important;
    }

    /* Glassmorphism for Login & Cards */
    .stForm, .stMetric, .css-1r6slb0, .e1tzps7n2 {
        background: rgba(22, 27, 34, 0.7);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(197, 160, 89, 0.2);
        border-radius: 15px;
        padding: 10px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }

    /* Lift Effect on Hover for page links */
    [data-testid="stPageLink-NavLink"] {
        transition: all 0.3s ease;
        padding: 10px !important;
        border-radius: 8px !important;
    }
    [data-testid="stPageLink-NavLink"]:hover {
        transform: translateX(10px);
        background-color: rgba(197, 160, 89, 0.1) !important;
    }

    /* Primary Button Lift */
    div.stButton > button:first-child {
        background-color: #C5A059;
        color: #001F3F;
        font-weight: 700;
        border: none;
        border-radius: 8px;
        transition: all 0.3s ease;
        letter-spacing: 1px;
    }
    div.stButton > button:first-child:hover {
        transform: translateY(-3px);
        box-shadow: 0 5px 15px rgba(197, 160, 89, 0.4);
        background-color: #D4AF37;
    }

    /* Header Banner Styling */
    .header-banner {
        background-color: #001F3F;
        padding: 3rem;
        border-radius: 20px;
        border-left: 8px solid #C5A059;
        margin-bottom: 3rem;
        box-shadow: 0 10px 40px rgba(0,0,0,0.4);
    }
    .header-title {
        color: #C5A059;
        margin: 0;
        font-size: 3.5rem;
        font-weight: 800;
        letter-spacing: -1px;
        line-height: 1.1;
    }
    .header-subtitle {
        color: #FFFFFF;
        font-size: 1.2rem;
        margin-top: 10px;
        opacity: 0.8;
    }
    
    /* Technical KPI Lists */
    .kpi-container {
        display: flex;
        gap: 2rem;
        margin-bottom: 2rem;
    }
    .kpi-item {
        flex: 1;
        background: #161B22;
        border-top: 4px solid #C5A059;
        padding: 1.5rem;
        border-radius: 8px;
    }
    .kpi-label {
        color: #C5A059;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        font-weight: 600;
    }
    .kpi-value {
        color: #FFFFFF;
        font-size: 1.8rem;
        font-weight: 700;
        margin-top: 5px;
    }

    /* Page Link Card Style */
    .link-card {
        background: rgba(22, 27, 34, 0.7);
        padding: 2px;
        border-radius: 15px;
        border: 1px solid rgba(197, 160, 89, 0.15);
        margin-bottom: 20px;
        transition: all 0.3s ease;
    }
    .link-card:hover {
        border-color: #C5A059;
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    </style>
""", unsafe_allow_html=True)

def show_home():
    if "user" in st.session_state and st.session_state.user:
        banner_col1, banner_col2 = st.columns([1, 3])
        with banner_col1:
            st.image(LOGO_PATH, width=120)
        with banner_col2:
            st.markdown('''
                <div class="header-banner">
                    <h1 class="header-title">AUTOMATION<br>COMMAND CENTER</h1>
                    <p class="header-subtitle">Enterprise Grade Internal Tooling for High-Performance Growth.</p>
                </div>
            ''', unsafe_allow_html=True)
        
        st.write(f"Authenticated as: **{st.session_state.user.email}**")

        
        # High Impact KPI List
        st.markdown('''
            <div class="kpi-container">
                <div class="kpi-item">
                    <div class="kpi-label">System Integrity</div>
                    <div class="kpi-value">99.99% Uptime</div>
                </div>
                <div class="kpi-item">
                    <div class="kpi-label">Process Efficiency</div>
                    <div class="kpi-value">Auto-Scaling</div>
                </div>
                <div class="kpi-item">
                    <div class="kpi-label">Security Protocol</div>
                    <div class="kpi-value">Tier 1 Encryption</div>
                </div>
            </div>
        ''', unsafe_allow_html=True)

        st.divider()
        st.subheader("Active Automation Protocols")
        
        # Clean Page Links as Cards
        cols = st.columns(2)
        
        with cols[0]:
            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/1_Mens_Supplements.py", label="Men's Supplements Revenue", icon="📈")
            st.caption("Men's Supplements Channel-wise Revenue.")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/3_Category_Channel_Analysis.py", label="DUREX CHANNEL/CATEGORY", icon="📊")
            st.caption("Durex Channel-wise and Category-wise Report.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/5_AOV_Sales_Analysis.py", label="NEURO AOV INSIGHTS", icon="🧠")
            st.caption("Executive AOV & MoM Trend Dashboard for Neuro Brand.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/7_Inventory_Forecast_Analysis.py", label="NEURO INVENTORY FORECAST", icon="📈")
            st.caption("Predictive inventory and revenue modeling for Neuro.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/9_SKU_Performance_Report_Neuro.py", label="NEURO SKU PERFORMANCE", icon="📊")
            st.caption("Product-level revenue and growth analytics for Neuro.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/11_Category_Performance_Neuro.py", label="NEURO CATEGORY ANALYSIS", icon="📊")
            st.caption("Category-level revenue and growth analytics for Neuro.")
            st.markdown('</div>', unsafe_allow_html=True)

        with cols[1]:
            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/2_Affiliate_Tracking.py", label="Durex Partnerships & Affiliates Revenue", icon="🤝")
            st.caption("Durex Partnerships and Affiliates Revenue.")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/4_Geographic_Sales_Report_for_Neuro.py", label="NEURO GEO SALES", icon="🌍")
            st.caption("Neuro Geographic Sales Report.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/6_Durex_AOV_Sales_Analysis.py", label="DUREX AOV INSIGHTS", icon="💊")
            st.caption("Executive AOV & MoM Trend Dashboard for Durex Brand.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/8_Durex_Inventory_Forecast_Analysis.py", label="DUREX INVENTORY FORECAST", icon="📈")
            st.caption("Predictive inventory and revenue modeling for Durex.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/10_SKU_Performance_Report_Durex.py", label="DUREX SKU PERFORMANCE", icon="📊")
            st.caption("Product-level revenue and growth analytics for Durex.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="link-card">', unsafe_allow_html=True)
            st.page_link("pages/12_Combo_Product_Price_Mapping.py", label="COMBO PRODUCT MAPPING", icon="🔗")
            st.caption("Map Product Names to Combos and SKUs.")
            st.markdown('</div>', unsafe_allow_html=True)

        st.divider()
        _, foot_col2, _ = st.columns([1, 2, 1])
        with foot_col2:
            st.image(LOGO_PATH, width=120)
            st.markdown('<p style="text-align:center; color:#8B9BB4; font-size:0.75rem; letter-spacing:2px; text-transform:uppercase;">© 100 Days — Internal Use Only</p>', unsafe_allow_html=True)

        if st.sidebar.button("System Logout", use_container_width=True):
            logout_user()
            
    else:
        # Glassmorphism Login Container
        cols = st.columns([1, 2, 1])
        with cols[1]:
            st.markdown('<div style="text-align: center; margin-bottom: 1rem; margin-top: 0;">', unsafe_allow_html=True)
            st.image(LOGO_PATH, width=120)
            st.markdown('<p style="color:#8B9BB4; font-size:0.9rem; letter-spacing:2px; text-transform:uppercase; margin-top:0.5rem;">Automation Hub</p>', unsafe_allow_html=True)
            st.write("Powering growth through elite technical automation.")
            st.markdown('</div>', unsafe_allow_html=True)

            tab1, tab2 = st.tabs(["🔒 Secure Login", "📝 Register"])

            with tab1:
                with st.form("login_form"):
                    username = st.text_input("Username", placeholder="Enter your username")
                    password = st.text_input("Password", type="password", placeholder="Enter your password")
                    submit = st.form_submit_button("AUTHENTICATE", use_container_width=True)
                    
                    if submit:
                        if not username or not password:
                            st.error("Fields cannot be empty.")
                        else:
                            success, message = login_user(username, password)
                            if success:
                                st.success("Access Granted. Redirecting...")
                                st.rerun()
                            else:
                                st.error(f"Authentication Failed: {message}")

            with tab2:
                st.markdown("""
                    <div style="
                        background: rgba(197,160,89,0.08);
                        border: 1px solid rgba(197,160,89,0.35);
                        border-radius: 12px;
                        padding: 1.5rem 2rem;
                        margin-top: 1rem;
                    ">
                        <p style="color:#C5A059; font-weight:700; font-size:1rem; margin-bottom:0.5rem; letter-spacing:1px;">🔑 DEMO ACCESS CREDENTIALS</p>
                        <p style="color:#FFFFFF; margin:0;"><strong>Username:</strong> ArnavAggarwal</p>
                        <p style="color:#FFFFFF; margin:0;"><strong>Password:</strong> 30September</p>
                        <p style="color:#8B9BB4; font-size:0.8rem; margin-top:0.8rem;">
                            Use these credentials on the Login tab to access the platform.
                            Self-registration is currently disabled.
                        </p>
                    </div>
                """, unsafe_allow_html=True)

# Define Pages for Navigation
home_page = st.Page(show_home, title="Home", icon=":material/home:", default=True)
p1 = st.Page("pages/1_Mens_Supplements.py", title="Men's Supplements Revenue", icon=":material/analytics:")
p2 = st.Page("pages/2_Affiliate_Tracking.py", title="Durex Partnerships & Affiliates Revenue", icon=":material/handshake:")
p3 = st.Page("pages/3_Category_Channel_Analysis.py", title="Durex Channel & Category Report", icon=":material/bar_chart:")
p4 = st.Page("pages/4_Geographic_Sales_Report_for_Neuro.py", title="Neuro Geo Sales Report", icon=":material/public:")
p5 = st.Page("pages/5_AOV_Sales_Analysis.py", title="Neuro AOV Insights", icon=":material/trending_up:")
p6 = st.Page("pages/6_Durex_AOV_Sales_Analysis.py", title="Durex AOV Insights", icon=":material/medication:")
p7 = st.Page("pages/7_Inventory_Forecast_Analysis.py", title="Neuro Inventory Forecast", icon=":material/inventory:")
p8 = st.Page("pages/8_Durex_Inventory_Forecast_Analysis.py", title="Durex Inventory Forecast", icon=":material/history_toggle_off:")
p9 = st.Page("pages/9_SKU_Performance_Report_Neuro.py", title="Neuro SKU Performance", icon=":material/format_list_numbered:")
p10 = st.Page("pages/10_SKU_Performance_Report_Durex.py", title="Durex SKU Performance", icon=":material/format_list_numbered:")
p11 = st.Page("pages/11_Category_Performance_Neuro.py", title="Neuro Category Performance", icon=":material/category:")
p12 = st.Page("pages/12_Combo_Product_Price_Mapping.py", title="Combo Product Price Mapping", icon=":material/link:")

# Navigation setup
if "user" in st.session_state and st.session_state.user:
    pg = st.navigation({
        "System": [home_page],
        "Tools": [p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12]
    }, expanded=True)
else:
    pg = st.navigation([home_page], expanded=True)

pg.run()
