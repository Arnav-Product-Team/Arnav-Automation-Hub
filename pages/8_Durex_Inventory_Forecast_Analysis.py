import streamlit as st
import pandas as pd
import gspread
import gspread_formatting as gsf
from google.oauth2.service_account import Credentials
from gspread_formatting import CellFormat, TextFormat, Color, format_cell_range, set_column_width
import os
from api.auth_utils import check_auth

# Security Check
check_auth()

# --- CONFIGURATION ---
CREDENTIALS_PATH = os.path.join(os.getcwd(), "assets", "credentials.json")
SHEET_ID = "1yLl0hBlE0BPdwMnjb2vVTeoOTvwF0ubTkjB3ea1QLqw"
TAB_NAME = "Inventory Forecast"

# Custom CSS for this page
st.markdown("""
    <style>
    .header-banner {
        background-color: #001F3F;
        padding: 2.5rem;
        border-radius: 15px;
        border-left: 8px solid #C5A059;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    .header-title {
        color: #C5A059;
        margin: 0;
        font-size: 2.8rem;
        font-weight: 800;
        letter-spacing: -1px;
    }
    .header-subtitle {
        color: #FFFFFF;
        opacity: 0.8;
        font-size: 1.1rem;
        margin-top: 5px;
    }
    .kpi-container {
        display: flex;
        gap: 1.5rem;
        margin-bottom: 2rem;
    }
    .kpi-item {
        flex: 1;
        background: #161B22;
        border-top: 3px solid #C5A059;
        padding: 1.2rem;
        border-radius: 8px;
    }
    .kpi-label {
        color: #C5A059;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
    }
    .kpi-value {
        color: #FFFFFF;
        font-size: 1.5rem;
        font-weight: 700;
    }
    </style>
    <div class="header-banner">
        <h1 class="header-title">INVENTORY FORECAST - DUREX</h1>
        <p class="header-subtitle">Predictive revenue and inventory modeling for Durex Brand.</p>
    </div>
""", unsafe_allow_html=True)

# Technical KPI List
st.markdown('''
    <div class="kpi-container">
        <div class="kpi-item">
            <div class="kpi-label">Forecast Model</div>
            <div class="kpi-value">Variable MoM</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Forecast Horizon</div>
            <div class="kpi-value">Multi-Month</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Sync Status</div>
            <div class="kpi-value">Live-Push Ready</div>
        </div>
    </div>
''', unsafe_allow_html=True)

st.write("### Operational Control")
st.write("Upload Durex inventory report to predict future revenue and units (5% Feb, 18% March).")

# Sample Data & Link Section
col1, col2 = st.columns(2)
with col1:
    sample_path = os.path.join("assets", "durexinventoryreport.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button(
                label="📥 Download Durex Sample Template",
                data=f,
                file_name="durexinventoryreport.csv",
                mime="text/csv",
                use_container_width=True
            )
with col2:
    st.link_button("🔗 Open Durex Forecast Sheet", f"https://docs.google.com/spreadsheets/d/{SHEET_ID}", use_container_width=True)

st.divider()

def sync_to_sheets(upload_data):
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    creds = Credentials.from_service_account_file(CREDENTIALS_PATH, scopes=scope)
    client = gspread.authorize(creds)
    
    spreadsheet = client.open_by_key(SHEET_ID)
    
    try:
        sheet = spreadsheet.worksheet(TAB_NAME)
    except gspread.exceptions.WorksheetNotFound:
        sheet = spreadsheet.add_worksheet(title=TAB_NAME, rows="1000", cols="26")

    sheet.clear()
    sheet.update('A1', upload_data)
    
    # Basic Formatting
    header_fmt = CellFormat(
        backgroundColor=Color(0.1, 0.3, 0.2),
        textFormat=TextFormat(bold=True, foregroundColor=Color(1, 1, 1), fontSize=11),
        horizontalAlignment='CENTER'
    )
    format_cell_range(sheet, 'A4:S4', header_fmt)
    set_column_width(sheet, 'A', 350)

def process_inventory_data(df):
    df.columns = df.columns.str.strip()
    df['Month'] = pd.to_datetime(df['Month'])
    
    unique_products = df['Product title'].unique()
    report_data = []

    for product in unique_products:
        prod_df = df[df['Product title'] == product]
        
        jan_data = prod_df[prod_df['Month'].dt.month == 1]
        feb_data = prod_df[prod_df['Month'].dt.month == 2]
        mar_data = prod_df[prod_df['Month'].dt.month == 3]

        jan_rev = jan_data['Net sales'].sum()
        jan_qty = jan_data['Net items sold'].sum()
        
        feb_rev = feb_data['Net sales'].sum()
        feb_qty = feb_data['Net items sold'].sum()
        
        mar_rev = mar_data['Net sales'].sum()
        mar_qty = mar_data['Net items sold'].sum()

        # Durex Predictions: 5% for Feb, 18% for March
        feb_pred_rev = jan_rev * 1.05
        feb_pred_qty = round(jan_qty * 1.05)
        
        feb_variance_rev = feb_rev - feb_pred_rev
        feb_variance_qty = feb_qty - feb_pred_qty
        
        feb_rev_pct = (feb_variance_rev / feb_pred_rev * 100) if feb_pred_rev != 0 else 0
        feb_qty_pct = (feb_variance_qty / feb_pred_qty * 100) if feb_pred_qty != 0 else 0
        
        mar_pred_rev = feb_rev * 1.18
        mar_pred_qty = round(feb_qty * 1.18)
        
        mar_variance_rev = mar_rev - mar_pred_rev
        mar_variance_qty = mar_qty - mar_pred_qty
        
        mar_rev_pct = (mar_variance_rev / mar_pred_rev * 100) if mar_pred_rev != 0 else 0
        mar_qty_pct = (mar_variance_qty / mar_pred_qty * 100) if mar_pred_qty != 0 else 0

        report_data.append([
            product,
            round(jan_rev, 2),
            int(jan_qty),
            round(feb_pred_rev, 2),
            int(feb_pred_qty),
            round(feb_rev, 2),
            int(feb_qty),
            round(feb_variance_rev, 2),
            f"{round(feb_rev_pct, 2)}%",
            int(feb_variance_qty),
            f"{round(feb_qty_pct, 2)}%",
            round(mar_pred_rev, 2),
            int(mar_pred_qty),
            round(mar_rev, 2),
            int(mar_qty),
            round(mar_variance_rev, 2),
            f"{round(mar_rev_pct, 2)}%",
            int(mar_variance_qty),
            f"{round(mar_qty_pct, 2)}%"
        ])

    headers = [
        "Product Title", "Jan Actual Rev", "Jan Actual Units", 
        "Feb Pred Rev (+5%)", "Feb Pred Units (+5%)", "Feb Actual Rev", "Feb Actual Units",
        "Feb Rev Variance", "Feb Rev % Change", "Feb Unit Variance", "Feb Unit % Change",
        "Mar Pred Rev (+18%)", "Mar Pred Units (+18%)", "Mar Actual Rev", "Mar Actual Units",
        "Mar Rev Variance", "Mar Rev % Change", "Mar Unit Variance", "Mar Unit % Change"
    ]
    
    return report_data, headers

# --- UI LOGIC ---
uploaded_file = st.file_uploader("Upload Durex Inventory Report CSV", type=["csv"])

if uploaded_file:
    df_raw = pd.read_csv(uploaded_file)
    with st.status("Generating Durex Forecast...", expanded=True) as status:
        report_data, headers = process_inventory_data(df_raw)
        report_df = pd.DataFrame(report_data, columns=headers)
        status.update(label="Durex Forecast Ready!", state="complete", expanded=False)
    
    st.markdown("### 📈 Durex Inventory Forecast Summary")
    st.dataframe(report_df, use_container_width=True)
    
    if st.button("🚀 Push to Durex Forecast Sheets", use_container_width=True):
        try:
            upload_data = [
                ["Durex Inventory & Revenue Forecast"],
                ["Predicting Feb & March with 5% for Feb and 18% for March MoM Increment (Revenue & Units + Variance %)"],
                [],
                headers
            ] + report_data
            
            with st.status("Syncing with Durex Google Sheets...", expanded=True) as status:
                sync_to_sheets(upload_data)
                status.update(label="Sync Successful!", state="complete", expanded=False)
            st.balloons()
            st.success(f"✅ Durex Forecast Dashboard updated!")
            st.markdown(f"**[Open Durex Sheet](https://docs.google.com/spreadsheets/d/{SHEET_ID})**")
        except Exception as e:
            st.error(f"Sync failed: {str(e)}")
