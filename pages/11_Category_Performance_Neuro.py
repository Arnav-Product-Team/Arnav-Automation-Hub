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
CREDENTIALS_PATH = os.path.join(os.getcwd(), "assets", "credentials.json")
SHEET_ID = "1A5hR0w9gqsrVuhUeDUmdM0fh7GJrcvYQsiQ34HvOiSo"
TAB_NAME = "Category Performance Dashboard"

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
        <h1 class="header-title">CATEGORY ANALYTICS</h1>
        <p class="header-subtitle">Performance breakdown by product type and category clustering for Neuro Brand.</p>
    </div>
""", unsafe_allow_html=True)

# Technical KPI List
st.markdown('''
    <div class="kpi-container">
        <div class="kpi-item">
            <div class="kpi-label">Analysis depth</div>
            <div class="kpi-value">Category Level</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Month Detection</div>
            <div class="kpi-value">Auto-Scaling</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Sync status</div>
            <div class="kpi-value">Live-Push Ready</div>
        </div>
    </div>
''', unsafe_allow_html=True)

st.write("### Operational Control")
st.write("Upload Neuro category data to generate a detailed monthly revenue analysis and sync to Google Sheets.")

# Sample Data & Link Section
col1, col2 = st.columns(2)
with col1:
    sample_path = os.path.join("assets", "Neuro Category Performance Dashboard - Arnav.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button(
                label="📥 Download Category Sample Template",
                data=f,
                file_name="Neuro_Category_Performance.csv",
                mime="text/csv",
                use_container_width=True
            )
with col2:
    st.link_button("🔗 Open Category Result Sheet", f"https://docs.google.com/spreadsheets/d/{SHEET_ID}", use_container_width=True)

st.divider()

def apply_visual_formatting(sheet, start_row, end_row, col_count):
    header_fmt = CellFormat(
        backgroundColor=Color(0.1, 0.1, 0.4),
        textFormat=TextFormat(bold=True, foregroundColor=Color(1, 1, 1)),
        horizontalAlignment='CENTER'
    )
    format_cell_range(sheet, f'A{start_row}:Z{start_row}', header_fmt)
    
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
    
    sheet.update_acell('A1', 'CATEGORY PERFORMANCE SUMMARY - NEURO')
    sheet.format('A1', {'textFormat': {'bold': True, 'fontSize': 16, 'foregroundColor': {'red': 0.1, 'green': 0.1, 'blue': 0.5}}})
    
    summary_headers = [summary_df.columns.values.tolist()]
    summary_values = summary_df.values.tolist()
    sheet.update('A3', summary_headers + summary_values)
    format_cell_range(sheet, 'A3:D3', CellFormat(backgroundColor=Color(0.1, 0.1, 0.4), textFormat=TextFormat(bold=True, foregroundColor=Color(1, 1, 1))))
    
    table_start_row = len(summary_df) + 6
    sheet.update_acell(f'A{table_start_row - 1}', 'DETAILED MONTHLY REVENUE ANALYSIS')
    sheet.format(f'A{table_start_row - 1}', {'textFormat': {'bold': True, 'fontSize': 12}})
    
    main_headers = [df.columns.values.tolist()]
    main_values = df.values.tolist()
    sheet.update(f'A{table_start_row}', main_headers + main_values)
    
    apply_visual_formatting(sheet, table_start_row, table_start_row + len(df), len(df.columns))

def process_category_data(df):
    df.columns = df.columns.str.strip()
    df['Product type'] = df['Product type'].fillna('Uncategorized')
    
    pivot_df = df.pivot_table(
        index='Product type',
        columns='Month',
        values='Net sales',
        aggfunc='sum'
    ).reset_index().fillna(0)
    
    month_cols = [c for c in pivot_df.columns if c != 'Product type']
    try:
        sorted_months = sorted(month_cols, key=lambda x: pd.to_datetime(x))
    except:
        sorted_months = sorted(month_cols)
        
    pivot_df = pivot_df[['Product type'] + sorted_months]
    
    totals = []
    growth_rates = []
    
    for i in range(len(pivot_df)):
        rev_sum = 0
        for m in sorted_months:
            rev_sum += pivot_df.loc[i, m]
        totals.append(round(rev_sum, 2))
        
        start_val = pivot_df.loc[i, sorted_months[0]]
        end_val = pivot_df.loc[i, sorted_months[-1]]
        
        growth = ((end_val - start_val) / start_val * 100) if start_val > 0 else 0
        growth_rates.append(round(growth, 2))
        
    pivot_df['Grand Total'] = totals
    pivot_df['Growth %'] = growth_rates
    pivot_df = pivot_df.sort_values(by='Grand Total', ascending=False)
    
    top_rev = pivot_df.nlargest(5, 'Grand Total')[['Product type', 'Grand Total']]
    top_gro = pivot_df.nlargest(5, 'Growth %')[['Product type', 'Growth %']]
    
    top_rev = top_rev.rename(columns={'Product type': 'Top Categories', 'Grand Total': 'Revenue'})
    top_gro = top_gro.rename(columns={'Product type': 'Fastest Growing', 'Growth %': 'Growth'})
    
    summary_df = pd.concat([top_rev.reset_index(drop=True), top_gro.reset_index(drop=True)], axis=1)
    
    return pivot_df, summary_df

# --- UI LOGIC ---
uploaded_file = st.file_uploader("Upload Neuro Category Performance CSV", type=["csv"])

if uploaded_file:
    df_raw = pd.read_csv(uploaded_file)
    with st.status("Analyzing Category Data...", expanded=True) as status:
        final_pivot, final_summary = process_category_data(df_raw)
        status.update(label="Analysis Complete!", state="complete", expanded=False)
    
    st.markdown("### 📊 Category Performance Insights")
    st.table(final_summary)
    
    st.markdown("### 🗓️ Detailed Monthly Analysis")
    st.dataframe(final_pivot, use_container_width=True)
    
    if st.button("🚀 Push to Category Dashboard", use_container_width=True):
        try:
            with st.status("Syncing with Enterprise Cloud...", expanded=True) as status:
                sync_to_sheets(final_pivot, final_summary)
                status.update(label="Sync Successful!", state="complete", expanded=False)
            st.balloons()
            st.success(f"✅ Category Dashboard updated!")
            st.markdown(f"**[Open Result Sheet](https://docs.google.com/spreadsheets/d/{SHEET_ID})**")
        except Exception as e:
            st.error(f"Sync failed: {str(e)}")
