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
TAB_NAME = "SKU Performance Report"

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
        <h1 class="header-title">SKU PERFORMANCE - DUREX</h1>
        <p class="header-subtitle">Advanced product-level revenue and growth analytics for Durex Brand.</p>
    </div>
""", unsafe_allow_html=True)

# Technical KPI List
st.markdown('''
    <div class="kpi-container">
        <div class="kpi-item">
            <div class="kpi-label">Analysis depth</div>
            <div class="kpi-value">SKU Level</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Growth Tracking</div>
            <div class="kpi-value">Full Period</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Sync status</div>
            <div class="kpi-value">Enterprise Tier</div>
        </div>
    </div>
''', unsafe_allow_html=True)

st.write("### Operational Control")
st.write("Upload Durex SKU data to generate a comprehensive monthly performance report and sync to Google Sheets.")

# Sample Data & Link Section
col1, col2 = st.columns(2)
with col1:
    sample_path = os.path.join("assets", "DurexSkuperformancedata.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button(
                label="📥 Download Durex SKU Sample Template",
                data=f,
                file_name="DurexSkuperformancedata.csv",
                mime="text/csv",
                use_container_width=True
            )
with col2:
    st.link_button("🔗 Open Durex SKU Performance Sheet", f"https://docs.google.com/spreadsheets/d/{SHEET_ID}", use_container_width=True)

st.divider()

def sync_to_sheets(df, summary_df):
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(CREDENTIALS_PATH, scopes=scope)
    client = gspread.authorize(creds)
    
    spreadsheet = client.open_by_key(SHEET_ID)
    
    try:
        sheet = spreadsheet.worksheet(TAB_NAME)
    except gspread.exceptions.WorksheetNotFound:
        sheet = spreadsheet.add_worksheet(title=TAB_NAME, rows="1000", cols="26")

    sheet.clear()
    
    sheet.update_acell('A1', 'SKU PERFORMANCE SUMMARY - DUREX')
    sheet.format('A1', {'textFormat': {'bold': True, 'fontSize': 16, 'foregroundColor': {'red': 0.1, 'green': 0.3, 'blue': 0.2}}})
    
    # Summary Table
    sheet.update('A3', [summary_df.columns.values.tolist()] + summary_df.values.tolist())
    header_fmt = CellFormat(backgroundColor=Color(0.1, 0.3, 0.2), textFormat=TextFormat(bold=True, foregroundColor=Color(1, 1, 1)))
    format_cell_range(sheet, 'A3:D3', header_fmt)
    
    # Detailed Table
    table_start_row = len(summary_df) + 6
    sheet.update_acell(f'A{table_start_row - 1}', 'DETAILED MONTHLY SKU PERFORMANCE')
    sheet.format(f'A{table_start_row - 1}', {'textFormat': {'bold': True, 'fontSize': 12}})
    
    sheet.update(f'A{table_start_row}', [df.columns.values.tolist()] + df.values.tolist())
    format_cell_range(sheet, f'A{table_start_row}:Z{table_start_row}', header_fmt)
    set_column_width(sheet, 'B', 300)

def process_sku_report(df):
    df.columns = df.columns.str.strip()
    df['Product type'] = df['Product type'].fillna('Other')
    df['Product variant SKU'] = df['Product variant SKU'].astype(str)
    
    # Identify Month columns
    id_cols = ['Product variant SKU', 'Product title', 'Product type', 'Product variant title']
    
    pivot_df = df.pivot_table(
        index=id_cols,
        columns='Month',
        values='Net sales',
        aggfunc='sum'
    ).reset_index()
    
    # Get and sort months correctly
    month_columns = [col for col in pivot_df.columns if col not in id_cols]
    try:
        # Try to sort as dates
        sorted_months = sorted(month_columns, key=lambda x: pd.to_datetime(x))
    except:
        sorted_months = sorted(month_columns)
        
    pivot_df = pivot_df[id_cols + sorted_months]
    
    # Dynamic Growth Logic
    pivot_df['Grand Total Revenue'] = pivot_df[sorted_months].sum(axis=1).round(2)
    
    first_month = sorted_months[0]
    last_month = sorted_months[-1]
    growth_label = f'Growth % ({first_month} vs {last_month})'
    
    def calculate_growth(row):
        first_val = row[first_month]
        last_val = row[last_month]
        if first_val > 0:
            return round(((last_val - first_val) / first_val) * 100, 2)
        return 0
    
    pivot_df[growth_label] = pivot_df.apply(calculate_growth, axis=1)
    
    # Summary Insights
    top_revenue = pivot_df.nlargest(5, 'Grand Total Revenue')[['Product title', 'Grand Total Revenue']]
    top_growth = pivot_df.nlargest(5, growth_label)[['Product title', growth_label]]
    
    top_revenue = top_revenue.rename(columns={'Product title': 'Top Revenue SKUs'})
    top_growth = top_growth.rename(columns={'Product title': 'Top Growing SKUs'})
    
    summary_df = pd.concat([top_revenue.reset_index(drop=True), top_growth.reset_index(drop=True)], axis=1)
    
    pivot_df = pivot_df.sort_values(by='Grand Total Revenue', ascending=False).fillna(0)
    
    return pivot_df, summary_df

# --- UI LOGIC ---
uploaded_file = st.file_uploader("Upload Durex SKU Performance CSV", type=["csv"])

if uploaded_file:
    df_raw = pd.read_csv(uploaded_file)
    with st.status("Analyzing Durex SKU Performance...", expanded=True) as status:
        final_data, summary_data = process_sku_report(df_raw)
        status.update(label="Durex Analysis Complete!", state="complete", expanded=False)
    
    st.markdown("### 📊 Durex SKU Performance Insights")
    st.table(summary_data)
    
    st.markdown("### 🗓️ Detailed Durex SKU Data")
    st.dataframe(final_data, use_container_width=True)
    
    if st.button("🚀 Push to Durex SKU Performance Sheets", use_container_width=True):
        try:
            with st.status("Syncing with Enterprise Cloud...", expanded=True) as status:
                sync_to_sheets(final_data, summary_data)
                status.update(label="Sync Successful!", state="complete", expanded=False)
            st.balloons()
            st.success(f"✅ Durex SKU Performance Report updated!")
            st.markdown(f"**[Open Durex Result Sheet](https://docs.google.com/spreadsheets/d/{SHEET_ID})**")
        except Exception as e:
            st.error(f"Sync failed: {str(e)}")
