import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import os
from api.auth_utils import check_auth

# Security Check
check_auth()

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
        <h1 class="header-title">PARTNER ATTRIBUTION</h1>
        <p class="header-subtitle">Cross-channel sales tracking and affiliate revenue analysis.</p>
    </div>
""", unsafe_allow_html=True)

# Technical KPI List
st.markdown('''
    <div class="kpi-container">
        <div class="kpi-item">
            <div class="kpi-label">Attribution Model</div>
            <div class="kpi-value">Last Click</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Partner Health</div>
            <div class="kpi-value">Active Sync</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Data Latency</div>
            <div class="kpi-value">< 1 Hour</div>
        </div>
    </div>
''', unsafe_allow_html=True)

st.write("### Partner Performance Dashboard")
st.write("Track daily partner sales and performance metrics automatically.")

# --- CONFIGURATION ---
BASE_DIR = os.getcwd()
CREDENTIALS_PATH = os.path.join(BASE_DIR, "assets", "gokwik-automation-486618-570cfaef79c6.json")
SPREADSHEET_ID = "16jV28Mkkrkzllvwo8E4-qx-Tr3DcuEIdvu3ea0tsxqw"
SHEET_NAME = "Sheet1"

def process_data_chunk(df_day):
    # Ensure numeric types
    df_day["Grand Total"] = pd.to_numeric(df_day["Grand Total"], errors="coerce").fillna(0)
    df_day["Total Qty Ordered"] = pd.to_numeric(df_day["Total Qty Ordered"], errors="coerce").fillna(0)

    # 1. UTM Revenue
    remove_medium_values = ["ig", "fb", "an", "th", "{{site_source_name}}"]
    allowed_sources = ["adyogi", "google"]
    df_utm = df_day[(~df_day["Utm Medium"].isin(remove_medium_values)) & (df_day["Utm Source"].isin(allowed_sources))]
    utm_revenue = float(df_utm["Grand Total"].sum())

    # 2. 399 Logic
    df_399_campaign = df_day[df_day["Utm Campaign"] == "399"]
    df_remaining_after_399 = df_day.drop(df_399_campaign.index)
    df_399_coupon = df_remaining_after_399[df_remaining_after_399["Coupon Code"] == "PARPAYELAJ"]
    qty_399 = int(df_399_campaign["Total Qty Ordered"].sum() + df_399_coupon["Total Qty Ordered"].sum())
    rev_399 = float(df_399_campaign["Grand Total"].sum() + df_399_coupon["Grand Total"].sum())

    # 3. Delay Spray Logic
    df_delay_campaign = df_day[df_day["Utm Campaign"] == "Ajio_Delay_Spray"]
    df_remaining_after_delay = df_day.drop(df_delay_campaign.index)
    df_delay_coupon = df_remaining_after_delay[df_remaining_after_delay["Coupon Code"] == "PARPAYDSAJ"]
    qty_delay = int(df_delay_campaign["Total Qty Ordered"].sum() + df_delay_coupon["Total Qty Ordered"].sum())
    rev_delay = float(df_delay_campaign["Grand Total"].sum() + df_delay_coupon["Grand Total"].sum())

    # 4. Flipkart Delay
    df_fk_delay = df_day[(df_day["Coupon Code"] == "PARFK405") | (df_day["Utm Campaign"] == "DelaySpray")]
    qty_fk_delay, rev_fk_delay = int(df_fk_delay["Total Qty Ordered"].sum()), float(df_fk_delay["Grand Total"].sum())

    # 5. FK-SH Shilajit
    df_fk_sh = df_day[(df_day["Coupon Code"] == "PARFK402") | (df_day["Utm Campaign"] == "FK-SH")]
    qty_fk_sh, rev_fk_sh = int(df_fk_sh["Total Qty Ordered"].sum()), float(df_fk_sh["Grand Total"].sum())

    # 6. CRED Total
    df_cred = df_day[(df_day["Coupon Code"].isin(["PARPAYELCD", "PARDELAYCR"])) | (df_day["Utm Campaign"].isin(["Shilajit1", "delay-spray"]))]
    qty_cred, rev_cred = int(df_cred["Total Qty Ordered"].sum()), float(df_cred["Grand Total"].sum())

    # 7. GPAY Ecom
    df_gpay_ecom = df_day[(df_day["Coupon Code"] == "PARSH26683") | (df_day["Utm Campaign"] == "Gpay-Shilajit-Ecom3-New")]
    qty_gpay_ecom, rev_gpay_ecom = int(df_gpay_ecom["Total Qty Ordered"].sum()), float(df_gpay_ecom["Grand Total"].sum())

    # 8. GPAY North
    df_gpay_north = df_day[(df_day["Coupon Code"] == "PARSH30484") | (df_day["Utm Campaign"] == "Gpay-Shilajit-MCC-North")]
    qty_gpay_north, rev_gpay_north = int(df_gpay_north["Total Qty Ordered"].sum()), float(df_gpay_north["Grand Total"].sum())

    # 9. PARFKDS10 Campaign
    df_new_camp = df_day[(df_day["Coupon Code"] == "PARFKDS10") | (df_day["Utm Campaign"] == "_864_6a2e0b61d56fe5640a2d7e85_")]
    qty_new_camp, rev_new_camp = int(df_new_camp["Total Qty Ordered"].sum()), float(df_new_camp["Grand Total"].sum())

    return [
        utm_revenue, qty_399, rev_399, qty_delay, rev_delay,
        qty_fk_delay, rev_fk_delay, qty_fk_sh, rev_fk_sh,
        qty_cred, rev_cred, qty_gpay_ecom, rev_gpay_ecom, qty_gpay_north, rev_gpay_north,
        qty_new_camp, rev_new_camp
    ]

# UI Sections
st.info("""
1. **Upload**: Drop your Gokwik Order Report CSV here.
2. **Process**: The tool will calculate daily metrics for all detected days.
3. **Sync**: Push the results directly to your master Google Sheet.
""")

uploaded_file = st.file_uploader("Upload Gokwik Order Report", type=["csv"])

if uploaded_file:
    df_full = pd.read_csv(uploaded_file, low_memory=False)
    df_full.columns = df_full.columns.str.strip()

    # Processing dates
    df_full['Created At'] = pd.to_datetime(df_full['Created At'], dayfirst=True, errors='coerce')
    df_full['PureDate'] = df_full['Created At'].dt.date
    df_full = df_full.sort_values(by='Created At')

    unique_dates = sorted(df_full['PureDate'].dropna().unique())
    
    st.success(f"Detected {len(unique_dates)} unique days in the file.")
    
    all_results = []
    display_data = []

    with st.spinner("Calculating daily metrics..."):
        for d in unique_dates:
            df_day = df_full[df_full['PureDate'] == d].copy()
            daily_metrics = process_data_chunk(df_day)
            all_results.append(daily_metrics)
            
            # Format for display
            display_row = {'Date': d}
            col_names = [
                "UTM Rev", "399 Qty", "399 Rev", "Delay Qty", "Delay Rev",
                "FK Delay Qty", "FK Delay Rev", "FK SH Qty", "FK SH Rev",
                "CRED Qty", "CRED Rev", "GPAY Ecom Qty", "GPAY Ecom Rev", 
                "GPAY North Qty", "GPAY North Rev", "PARFKDS10 Qty", "PARFKDS10 Rev"
            ]
            for i, name in enumerate(col_names):
                display_row[name] = daily_metrics[i]
            display_data.append(display_row)

    st.subheader("📊 Preview Calculated Data")
    res_df = pd.DataFrame(display_data)
    st.dataframe(res_df, use_container_width=True)

    st.divider()
    st.subheader("🚀 Google Sheets Sync")
    
    if st.button("Push to Google Sheets"):
        try:
            with st.spinner("Connecting to Google Sheets..."):
                scope = ["https://www.googleapis.com/auth/spreadsheets"]
                if not os.path.exists(CREDENTIALS_PATH):
                    st.error(f"Credentials file missing at {CREDENTIALS_PATH}")
                    st.stop()
                    
                creds = Credentials.from_service_account_file(CREDENTIALS_PATH, scopes=scope)
                client = gspread.authorize(creds)
                sheet = client.open_by_key(SPREADSHEET_ID).worksheet(SHEET_NAME)

                # Find the first empty row in Column C (starting from row 5 as per logic)
                # We read column C to find the last entry
                column_c_values = sheet.col_values(3)
                # The user's code suggests starting data from row 5
                # next_row calculation: 5 + len(values from row 5 onwards)
                existing_data_in_c = column_c_values[4:] if len(column_c_values) >= 5 else []
                next_row = 5 + len(existing_data_in_c)

                # Update range
                end_row = next_row + len(all_results) - 1
                range_label = f"C{next_row}:S{end_row}"

                sheet.update(range_name=range_label, values=all_results)
                st.balloons()
                st.success(f"✅ Successfully uploaded {len(all_results)} days of data to rows {next_row}-{end_row}")
        except Exception as e:
            st.error(f"Sync failed: {str(e)}")

    # Also provide a local download option
    csv = res_df.to_csv(index=False).encode('utf-8')
    st.download_button("Download Processed CSV", csv, "affiliate_daily_report.csv", "text/csv")
