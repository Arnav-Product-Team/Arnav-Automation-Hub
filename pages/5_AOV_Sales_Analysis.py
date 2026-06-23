import streamlit as st
import pandas as pd
import gspread
import gspread_formatting as gsf
from google.oauth2.service_account import Credentials
from gspread_formatting import CellFormat, TextFormat, Color, format_cell_range, set_column_width, ConditionalFormatRule, GridRange, GradientRule, InterpolationPoint
import os
from api.auth_utils import check_auth

# Security Check
check_auth()

# --- CONFIGURATION ---
CREDENTIALS_PATH = os.path.join(os.getcwd(), "assets", "gokwik-automation-486618-570cfaef79c6.json")
SHEET_ID = "1A5hR0w9gqsrVuhUeDUmdM0fh7GJrcvYQsiQ34HvOiSo"
TAB_NAME = "AOV Analysis Report"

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
        <h1 class="header-title">AOV ANALYSIS - NEURO</h1>
        <p class="header-subtitle">Executive Performance Dashboard for Neuro Brand.</p>
    </div>
""", unsafe_allow_html=True)

# Technical KPI List
st.markdown('''
    <div class="kpi-container">
        <div class="kpi-item">
            <div class="kpi-label">Analysis Type</div>
            <div class="kpi-value">MoM Growth</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Month Detection</div>
            <div class="kpi-value">Auto-Scaling</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Precision</div>
            <div class="kpi-value">Ultra HD Sync</div>
        </div>
    </div>
''', unsafe_allow_html=True)

st.write("### Operational Control")
st.write("Upload your AOV Analysis CSV to generate the MoM trend report and sync to Google Sheets.")

# Sample Data & Link Section
col1, col2 = st.columns(2)
with col1:
    sample_path = os.path.join("assets", "Neuro AOV Analysis Report - Arnav.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button(
                label="📥 Download Sample CSV Template",
                data=f,
                file_name="AOV_Analysis_Sample.csv",
                mime="text/csv",
                use_container_width=True
            )
with col2:
    st.link_button("🔗 Open Result Google Sheet", f"https://docs.google.com/spreadsheets/d/{SHEET_ID}", use_container_width=True)

st.divider()

def apply_aov_visuals(sheet, start_row, end_row, col_count):
    # Professional dark green header for AOV
    header_fmt = CellFormat(
        backgroundColor=Color(0.1, 0.3, 0.2),
        textFormat=TextFormat(bold=True, foregroundColor=Color(1, 1, 1), fontSize=11),
        horizontalAlignment='CENTER'
    )
    format_cell_range(sheet, f'A{start_row}:Z{start_row}', header_fmt)
    
    # Apply color scale to the AOV and Total Sales rows
    last_col_letter = chr(64 + col_count)
    data_range = f'B{start_row+1}:{last_col_letter}{end_row}'
    
    rule = ConditionalFormatRule(
        ranges=[GridRange.from_a1_range(data_range, sheet)],
        gradientRule=GradientRule(
            minpoint=InterpolationPoint(color=Color(1, 0.9, 0.9), type='MIN'),
            midpoint=InterpolationPoint(color=Color(1, 1, 0.8), type='PERCENTILE', value='50'),
            maxpoint=InterpolationPoint(color=Color(0.7, 1, 0.7), type='MAX')
        )
    )
    
    rules = gsf.get_conditional_format_rules(sheet)
    rules.append(rule)
    rules.save()
    
    set_column_width(sheet, 'A', 220)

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
    
    # Main Dashboard Title
    sheet.update_acell('A1', 'EXECUTIVE AOV & SALES PERFORMANCE DASHBOARD')
    sheet.format('A1', {'textFormat': {'bold': True, 'fontSize': 18, 'foregroundColor': {'red': 0.1, 'green': 0.3, 'blue': 0.2}}})
    
    # Summary Analysis Section
    sheet.update('A3', [summary_df.columns.values.tolist()] + summary_df.values.tolist())
    
    # Detailed Month-on-Month Table
    table_start_row = len(summary_df) + 6
    sheet.update_acell(f'A{table_start_row - 1}', 'MONTH-OVER-MONTH TREND ANALYSIS')
    sheet.format(f'A{table_start_row - 1}', {'textFormat': {'bold': True, 'fontSize': 12}})
    
    sheet.update(f'A{table_start_row}', [df.columns.values.tolist()] + df.values.tolist())
    
    apply_aov_visuals(sheet, table_start_row, table_start_row + len(df), len(df.columns))

def process_aov_data(df):
    # Metrics to track over time
    metrics = ['Average order value', 'Total sales', 'Orders', 'Gross sales']
    
    # Ensure columns exist
    df.columns = df.columns.str.strip()
    
    pivot_df = df.pivot_table(
        index=None,
        columns='Month',
        values=metrics,
        aggfunc='mean' 
    ).reset_index()
    
    pivot_df = pivot_df.rename(columns={'index': 'Performance Metric'})
    
    # Calculate In-Depth Summary Statistics
    avg_lifetime_aov = round(df['Average order value'].mean(), 2)
    total_period_sales = round(df['Total sales'].sum(), 2)
    total_orders = int(df['Orders'].sum())
    
    # Find best performing months
    best_aov_month = df.loc[df['Average order value'].idxmax(), 'Month']
    best_aov_value = df['Average order value'].max()
    
    summary_data = {
        'Key Performance Indicator': [
            'Average AOV (Full Period)', 
            'Total Orders Processed', 
            'Total Net Revenue', 
            'Peak AOV Month', 
            'Peak AOV Value'
        ],
        'Result': [
            f"₹{avg_lifetime_aov}", 
            total_orders, 
            f"₹{total_period_sales}", 
            best_aov_month, 
            f"₹{best_aov_value}"
        ]
    }
    summary_df = pd.DataFrame(summary_data)
    
    return pivot_df, summary_df

# --- UI LOGIC ---
uploaded_file = st.file_uploader("Upload AOV Analysis CSV", type=["csv"])

if uploaded_file:
    with st.status("Initializing Analysis...", expanded=True) as status:
        df_raw = pd.read_csv(uploaded_file)
        data_table, summary_table = process_aov_data(df_raw)
        status.update(label="Analysis Complete!", state="complete", expanded=False)
    
    st.markdown("### 📊 Performance Summary")
    st.table(summary_table)
    
    st.markdown("### 🗓️ Month-on-Month Trends")
    st.dataframe(data_table, use_container_width=True)
    
    if st.button("🚀 Push to Google Sheets", use_container_width=True):
        try:
            with st.status("Syncing with Google Sheets...", expanded=True) as status:
                sync_to_sheets(data_table, summary_table)
                status.update(label="Sync Successful!", state="complete", expanded=False)
            st.balloons()
            st.success(f"✅ Dashboard updated in tab: {TAB_NAME}")
            st.markdown(f"**[Open Google Sheet](https://docs.google.com/spreadsheets/d/{SHEET_ID})**")
        except Exception as e:
            st.error(f"Sync failed: {str(e)}")
