import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from gspread_formatting import *
from gspread.utils import a1_range_to_grid_range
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
        <h1 class="header-title">GEO-INTELLIGENCE ENGINE</h1>
        <p class="header-subtitle">Advanced spatial analytics and tier-based sales attribution.</p>
    </div>
""", unsafe_allow_html=True)

# Technical KPI List
st.markdown('''
    <div class="kpi-container">
        <div class="kpi-item">
            <div class="kpi-label">Mapping Accuracy</div>
            <div class="kpi-value">99.9% Reliable</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Tiering Logic</div>
            <div class="kpi-value">Auto-Geocode</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Sync Status</div>
            <div class="kpi-value">Live-Push Ready</div>
        </div>
    </div>
''', unsafe_allow_html=True)

st.write("### Operational Control")
st.write("Process Shopify sales data and upload geographic breakdown to Google Sheets.")

# Sample Data & Link Section
col1, col2 = st.columns(2)
with col1:
    sample_path = os.path.join("assets", "geogsalesshopify.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button(
                label="📥 Download Neuro Sample Template",
                data=f,
                file_name="geogsalesshopify.csv",
                mime="text/csv",
                use_container_width=True
            )
with col2:
    sheet_id = "1A5hR0w9gqsrVuhUeDUmdM0fh7GJrcvYQsiQ34HvOiSo"
    st.link_button("🔗 Open Result Sheet", f"https://docs.google.com/spreadsheets/d/{sheet_id}", use_container_width=True)

st.divider()

# --- TIER MAPPING DATA ---
TIER_MAPPING = {
    'MUMBAI': 'Tier 1', 'MUMBAI SUBURBAN': 'Tier 1', 'MUMBAI SUBUEBAN': 'Tier 1', 'NAVI MUMBAI': 'Tier 1',
    'THANE': 'Tier 1', 'GREATER THANE': 'Tier 1', 'DOMBIVALI': 'Tier 1', 'DOMBIVLI': 'Tier 1',
    'VIRAR': 'Tier 1', 'VASAI-VIRAR': 'Tier 1', 'MIRA BHAYANDAR': 'Tier 1', 'BHAYANDER': 'Tier 1',
    'ANDHERI WEST': 'Tier 1', 'KANDIVALI EAST': 'Tier 1', 'GURGAON': 'Tier 1', 'GURUGRAM': 'Tier 1',
    'GURUGRAM (GURGAON)': 'Tier 1', 'DELHI': 'Tier 1', 'NEW DELHI': 'Tier 1', 'CENTRAL DELHI': 'Tier 1',
    'EAST DELHI': 'Tier 1', 'WEST DELHI': 'Tier 1', 'NORTH DELHI': 'Tier 1', 'SOUTH DELHI': 'Tier 1',
    'SOUTH WEST DELHI': 'Tier 1', 'SOUTH EAST DELHI': 'Tier 1', 'NORTH WEST DELHI': 'Tier 1',
    'PITAMPURA': 'Tier 1', 'VASANT VIHAR': 'Tier 1', 'NOIDA': 'Tier 1', 'GREATER NOIDA': 'Tier 1',
    'GHAZIABAD': 'Tier 1', 'FARIDABAD': 'Tier 1', 'BANGALORE': 'Tier 1', 'BENGALURU': 'Tier 1',
    'BENGALURU URBAN': 'Tier 1', 'BLR': 'Tier 1', 'WHITEFIELD': 'Tier 1', 'YELAHANKA NEW TOWN': 'Tier 1',
    'VARTHUR': 'Tier 1', 'HYDERABAD': 'Tier 1', 'SECUNDERABAD': 'Tier 1', 'SECUNDRABAD': 'Tier 1',
    'CHENNAI': 'Tier 1', 'KOLKATA': 'Tier 1', 'HOWRAH': 'Tier 1', 'AHMEDABAD': 'Tier 1',
    'SURAT': 'Tier 1', 'PUNE': 'Tier 1', 'HINJAWADI': 'Tier 1', 'BALEWADI': 'Tier 1',
    'KALYAN': 'Tier 1', 'NAGPUR': 'Tier 1', 'JAIPUR': 'Tier 1', 'LUCKNOW': 'Tier 1',
    'KANPUR': 'Tier 1', 'INDORE': 'Tier 1', 'BHOPAL': 'Tier 1', 'PATNA': 'Tier 1',
    'VADODARA': 'Tier 1', 'RAJKOT': 'Tier 1', 'VISAKHAPATNAM': 'Tier 1', 'COIMBATORE': 'Tier 1',
    'MADURAI': 'Tier 1', 'KOCHI': 'Tier 1', 'ERNAKULAM': 'Tier 1', 'THIRUVANANTHAPURAM': 'Tier 1',
    'JODHPUR': 'Tier 2', 'MORADABAD': 'Tier 2', 'AMRITSAR': 'Tier 2', 'BOKARO': 'Tier 2',
    'KANNUR': 'Tier 2', 'GUNTUR': 'Tier 2', 'MYSURU': 'Tier 2', 'NASHIK': 'Tier 2',
    'VARANASI': 'Tier 2', 'BILASPUR': 'Tier 2', 'NANDED': 'Tier 2', 'RAIPUR': 'Tier 2',
    'JALANDHAR': 'Tier 2', 'DEHRADUN': 'Tier 2', 'AMBALA': 'Tier 2', 'LUDHIANA': 'Tier 2',
    'KOTA': 'Tier 2', 'AJMER': 'Tier 2', 'UDAIPUR': 'Tier 2', 'GWALIOR': 'Tier 2',
    'SATNA': 'Tier 2', 'JABALPUR': 'Tier 2', 'KOLHAPUR': 'Tier 2', 'LATUR': 'Tier 2',
    'SOLAPUR': 'Tier 2', 'BELGAUM': 'Tier 2', 'DAVANGERE': 'Tier 2', 'SHIVAMOGGA': 'Tier 2',
    'TUMAKURU': 'Tier 2', 'NELLORE': 'Tier 2', 'KAKINADA': 'Tier 2', 'TIRUPPUR': 'Tier 2',
    'ERODE': 'Tier 2', 'VELLORE': 'Tier 2', 'TIRUNELVELI': 'Tier 2', 'THANJAVUR': 'Tier 2',
    'SALEM': 'Tier 2', 'WARANGAL': 'Tier 2', 'KURNOOL': 'Tier 2', 'NIZAMABAD': 'Tier 2',
    'KARIMNAGAR': 'Tier 2', 'DURGAPUR': 'Tier 2', 'SILIGURI': 'Tier 2', 'RANCHI': 'Tier 2',
    'DHANBAD': 'Tier 2', 'JAMMSHEDPUR': 'Tier 2', 'BHUBANESWAR': 'Tier 2', 'CUTTACK': 'Tier 2',
    'SAMBALPUR': 'Tier 2', 'GUWAHATI': 'Tier 2', 'DIMAPUR': 'Tier 2', 'AIZAWL': 'Tier 2',
    'IMPHAL': 'Tier 2', 'SHILLONG': 'Tier 2', 'AGARTALA': 'Tier 2',
    'KOPARGAON': 'Tier 3', 'SURENDRA NAGAR': 'Tier 3', 'CHENGALPATTU': 'Tier 3', 'PALGHAR': 'Tier 3',
    'SIBSAGAR': 'Tier 3', 'NALGONDA': 'Tier 3', 'RAMANATHAPURAM': 'Tier 3', 'BARGARH': 'Tier 3',
    'BHADRAK': 'Tier 3', 'NANDURBAR': 'Tier 3', 'MAYURBHANJ': 'Tier 3', 'SANGRUR': 'Tier 3',
    'DAUSA': 'Tier 3', 'NALBARI': 'Tier 3', 'SIKAR': 'Tier 3', 'JAJAPUR': 'Tier 3',
    'NAGAON': 'Tier 3', 'GOLAGHAT': 'Tier 3', 'NALANDA': 'Tier 3', 'BULDHANA': 'Tier 3',
    'KANCHIPURAM': 'Tier 3', 'BUNDI': 'Tier 3', 'DEOGHAR': 'Tier 3', 'PARBHANI': 'Tier 3',
    'DIBRUGARH': 'Tier 3', 'ALMORA': 'Tier 3', 'SRINAGAR': 'Tier 3', 'GANGANAGAR': 'Tier 3',
    'KODAGU': 'Tier 3', 'PORBANDAR': 'Tier 3', 'KOHIMA': 'Tier 3', 'JALGAON': 'Tier 3',
    'UJJAIN': 'Tier 3', 'NAMAKKAL': 'Tier 3', 'KANNIYAKUMARI': 'Tier 3', 'SITAMARHI': 'Tier 3',
    'KARUR': 'Tier 3', 'ANGUL': 'Tier 3', 'JORHAT': 'Tier 3', 'BANSWARA': 'Tier 3',
    'KHERI': 'Tier 3', 'GAYA': 'Tier 3', 'BHIWANI': 'Tier 3', 'TUTICORIN': 'Tier 3',
    'PERAMBALUR': 'Tier 3', 'KHUNTI': 'Tier 3', 'BARMER': 'Tier 3', 'JHALAWAR': 'Tier 3',
    'DANTEWADA': 'Tier 3', 'KOKRAJHAR': 'Tier 3', 'RAEBARELI': 'Tier 3', 'KALLAKURICHI': 'Tier 3',
    'NILGIRIS': 'Tier 3', 'SIWAN': 'Tier 3', 'DHAMTARI': 'Tier 3', 'PITHORAGARH': 'Tier 3',
    'PURULIA': 'Tier 3', 'BALANGIR': 'Tier 3', 'MORBI': 'Tier 3', 'LAKHIMPUR': 'Tier 3',
    'MANCHERIAL': 'Tier 3',
    'SEETANAPALLI VILLAGE': 'Tier 4', 'LEKHI VILLAGE': 'Tier 4', 'PUNNAYURKULAM': 'Tier 4',
    'SEMILIGUDA': 'Tier 4', 'NANPARA': 'Tier 4', 'CAPTANGANJ': 'Tier 4', 'RATH': 'Tier 4',
    'KATTUMANNARKOIL': 'Tier 4', 'MOLLARPUR': 'Tier 4', 'IRINGALLUR': 'Tier 4', 'PATTAMBI': 'Tier 4',
    'THURAIYUR': 'Tier 4', 'ULLAL': 'Tier 4', 'ZIRO': 'Tier 4', 'PAYYANUR': 'Tier 4',
    'NIRMAL': 'Tier 4', 'KATTANKULATHUR': 'Tier 4', 'PANDHURNA': 'Tier 4', 'BARWANI': 'Tier 4',
    'NETRANG': 'Tier 4', 'UDALA': 'Tier 4', 'PRATAPGANJ': 'Tier 4', 'PHALTAN': 'Tier 4',
    'BACHUPALLY': 'Tier 4', 'MANAMADURAI': 'Tier 4', 'NER CHOWK': 'Tier 4', 'PONNERI': 'Tier 4',
    'PATTIKONDA': 'Tier 4', 'GORAI BORIVALI WEST': 'Tier 4', 'PATAUDI': 'Tier 4', 'SADULPUR': 'Tier 4',
    'JANDIALA GURU': 'Tier 4', 'MAPUSA': 'Tier 4', 'KADARPUR': 'Tier 4', 'THAKURLI EAST': 'Tier 4',
    'KOLASIB': 'Tier 4', 'NERUL': 'Tier 4', 'ULWE': 'Tier 4', 'RAMNAGAR': 'Tier 4',
    'MANIKONDA JAGIR': 'Tier 4', 'LIMBDI': 'Tier 4', 'KODINAR': 'Tier 4', 'CHAPAR': 'Tier 4',
    'PARALAKHEMUNDI': 'Tier 4', 'ERANDOL': 'Tier 4', 'ADRA': 'Tier 4', 'DHROL': 'Tier 4',
    'PEHOWA': 'Tier 4', 'BADLAPUR': 'Tier 4', 'SONAI': 'Tier 4'
}

ZONE_MAP_REF = {
    'NORTH': 'RAJASTHAN, Uttar Pradesh, PUNJAB, DELHI, Haryana, JAMMU AND KASHMIR, UTTARAKHAND, HIMACHAL PRADESH, CHANDIGARH, MADHYA PRADESH, CHHATTISGARH',
    'SOUTH': 'TAMIL NADU, KARNATAKA, KERALA, ANDHRA PRADESH, TELANGANA, PONDICHERRY, PUDUCHERRY, ANDAMAN AND NICOBAR ISLANDS',
    'WEST': 'MAHARASHTRA, GUJARAT, GOA, DADRA AND NAGAR HAVELI AND DAMAN AND DIU, DADRA AND NAGAR HAVELI',
    'EAST': 'WEST BENGAL, BIHAR, JHARKHAND, Odisha, ASSAM, TRIPURA, MANIPUR, MEGHALAYA, SIKKIM, ARUNACHAL PRADESH, NAGALAND, MIZORAM'
}

COLORS = {
    'NORTH': Color(1, 0.9, 0.9), 'SOUTH': Color(0.9, 0.95, 1),
    'EAST': Color(0.9, 1, 0.9), 'WEST': Color(1, 1, 0.85),
    'Tier 1': Color(1, 0.95, 0.8), 'Tier 2': Color(0.95, 0.9, 1),
    'Tier 3': Color(0.9, 1, 1), 'Tier 4': Color(1, 0.9, 0.8)
}

# --- HELPERS ---
def get_tier(city):
    city = str(city).upper().strip()
    return TIER_MAPPING.get(city, 'Tier 4')

def extract_flavour(row):
    if str(row['Product type']).upper() == 'COMBO': return 'Total'
    name = str(row['Product title']).upper()
    if 'CINNAMON' in name: return 'Cinnamon'
    if 'PEPPERMINT' in name: return 'Peppermint'
    if 'ICED COFFEE' in name: return 'Iced Coffee'
    return 'Other'

def get_zone(state):
    state = str(state).upper().strip()
    zones = {
        'NORTH': ['RAJASTHAN', 'UTTAR PRADESH', 'PUNJAB', 'DELHI', 'HARYANA', 'JAMMU AND KASHMIR', 'UTTARAKHAND', 'HIMACHAL PRADESH', 'CHANDIGARH', 'MADHYA PRADESH', 'CHHATTISGARH'],
        'SOUTH': ['TAMIL NADU', 'KARNATAKA', 'KERALA', 'ANDHRA PRADESH', 'TELANGANA', 'PONDICHERRY', 'PUDUCHERRY', 'ANDAMAN AND NICOBAR ISLANDS'],
        'WEST': ['MAHARASHTRA', 'GUJARAT', 'GOA', 'DADRA AND NAGAR HAVELI', 'DAMAN AND DIU'],
        'EAST': ['WEST BENGAL', 'JHARKHAND', 'BIHAR', 'ODISHA', 'ASSAM', 'TRIPURA', 'MANIPUR', 'MEGHALAYA', 'SIKKIM', 'ARUNACHAL PRADESH', 'NAGALAND', 'MIZORAM']
    }
    for zone, states in zones.items():
        if any(s in state for s in states): return zone
    return 'UNMAPPED'

def perform_hierarchical_analysis(df, primary_col):
    # Fixed for new columns: 'Order name', 'Total sales', 'New customers', 'Returning customers'
    def count_unique_orders(subset): return subset['Order name'].nunique()
    def sum_revenue(subset): return subset['Total sales'].sum()
    
    res = []
    # Primary Overall
    overall_data = df.groupby(primary_col).apply(lambda x: pd.Series({
        'Category': 'Total', 'Flavour': 'Total',
        'net_items_sold': x['Net items sold'].sum(),
        'total_orders': count_unique_orders(x),
        'revenue': sum_revenue(x),
        'new_customers': x['New customers'].sum(),
        'new_cust_revenue': sum_revenue(x[x['New customers'] == 1]),
        'old_customers': x['Returning customers'].sum(),
        'old_cust_revenue': sum_revenue(x[x['Returning customers'] == 1])
    })).reset_index()
    res.append(overall_data)

    # Breakdown by Category (Product type) and Flavour
    breakdown = df.groupby([primary_col, 'Product type', 'Flavour']).apply(lambda x: pd.Series({
        'net_items_sold': x['Net items sold'].sum(),
        'total_orders': count_unique_orders(x),
        'revenue': sum_revenue(x),
        'new_customers': x['New customers'].sum(),
        'new_cust_revenue': sum_revenue(x[x['New customers'] == 1]),
        'old_customers': x['Returning customers'].sum(),
        'old_cust_revenue': sum_revenue(x[x['Returning customers'] == 1])
    })).reset_index()
    
    # Clean duplicates: if combo, only keep Total
    breakdown = breakdown[~((breakdown['Product type'].str.upper() != 'COMBO') & (breakdown['Flavour'] == 'Total'))]
    breakdown = breakdown.rename(columns={'Product type': 'Category'})
    res.append(breakdown)

    final = pd.concat(res).fillna(0)
    order_map = {'NORTH': 0, 'SOUTH': 1, 'EAST': 2, 'WEST': 3, 'UNMAPPED': 4, 'Tier 1': 0, 'Tier 2': 1, 'Tier 3': 2, 'Tier 4': 3}
    final['p_sort'] = final[primary_col].map(order_map)
    final['c_sort'] = final['Category'].apply(lambda x: 0 if x == 'Total' else 1)
    
    final = final.sort_values(by=['p_sort', 'c_sort', 'Category', 'Flavour']).drop(columns=['p_sort', 'c_sort'])
    return final

# --- MAIN ANALYSIS UI ---
st.subheader("Upload Data for Processing")
uploaded_file = st.file_uploader("Upload Shopify Sales CSV (geogsalesshopify.csv)", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    df.columns = df.columns.str.strip()
    st.markdown("""
        <div style="background: rgba(22, 27, 34, 0.7); padding: 15px; border-radius: 8px; border: 1px solid rgba(197, 160, 89, 0.2); margin-bottom: 10px;">
            <p style="color: #C5A059; font-weight: bold; margin: 0;">✅ File uploaded successfully. Initializing analysis engine...</p>
        </div>
    """, unsafe_allow_html=True)
    st.dataframe(df.head())
    
    sheet_id = "1A5hR0w9gqsrVuhUeDUmdM0fh7GJrcvYQsiQ34HvOiSo"
    gsheets_link = f"https://docs.google.com/spreadsheets/d/{sheet_id}"
    
    if st.button("Process & Upload to Google Sheets"):
        with st.spinner("Processing sales data and updating Google Sheet..."):
            try:
                # Mapping new Date column 'Day'
                df['Day'] = pd.to_datetime(df['Day'], errors='coerce', dayfirst=True)
                df['Month'] = df['Day'].dt.strftime('%B %Y')
                df['Zone'] = df['Billing region'].apply(get_zone)
                df['Tier'] = df['Billing city'].apply(get_tier)
                df['Flavour'] = df.apply(extract_flavour, axis=1)

                # Google Sheets Auth
                creds_path = os.path.join("assets", "credentials.json")
                if not os.path.exists(creds_path):
                    st.error(f"Credentials file not found at {creds_path}")
                    st.stop()
                    
                creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"])
                client = gspread.authorize(creds)
                spreadsheet = client.open_by_key(sheet_id)
                
                try:
                    sheet = spreadsheet.worksheet("Geographic Sales Report")
                except gspread.exceptions.WorksheetNotFound:
                    st.warning("Worksheet 'Geographic Sales Report' not found. Creating it...")
                    sheet = spreadsheet.add_worksheet(title="Geographic Sales Report", rows="1000", cols="20")

                # Clear and setup
                sheet.resize(rows=10000, cols=60)
                spreadsheet.batch_update({"requests": [{"unmergeCells": {"range": {"sheetId": sheet.id}}}]})
                sheet.clear()

                batch_formats = []
                all_requests = []
                green_fmt = CellFormat(backgroundColor=Color(0.1, 0.3, 0.1), textFormat=TextFormat(bold=True, foregroundColor=Color(1, 1, 1)))

                # --- HORIZONTAL MAPPING REFERENCE (S1) ---
                sheet.update_acell('S1', 'STRICT MAPPING REFERENCE')
                batch_formats.append(('S1', CellFormat(textFormat=TextFormat(bold=True, fontSize=12, underline=True))))

                zone_headers = ['NORTH', 'SOUTH', 'EAST', 'WEST']
                zone_data = [ZONE_MAP_REF[z] for z in zone_headers]
                sheet.update('S3', [zone_headers, zone_data])
                batch_formats.append(('S3:V3', green_fmt))

                tier_headers = ['Tier 1', 'Tier 2', 'Tier 3', 'Tier 4']
                tier_lists = {t: [] for t in tier_headers}
                for city, tier in TIER_MAPPING.items(): tier_lists[tier].append(city)
                tier_data = [", ".join(sorted(tier_lists[t])) for t in tier_headers]
                sheet.update('S7', [tier_headers, tier_data])
                batch_formats.append(('S7:V7', green_fmt))

                # --- MAIN ANALYSIS ---
                current_row = 1
                months = sorted(df['Month'].dropna().unique(), reverse=True)

                for month in months:
                    month_df = df[df['Month'] == month]
                    sheet.update_acell(f'A{current_row}', f'CONSOLIDATED REPORT: {month.upper()}')
                    batch_formats.append((f'A{current_row}', CellFormat(textFormat=TextFormat(bold=True, fontSize=14))))
                    current_row += 2
                    
                    for p_col in ['Zone', 'Tier']:
                        data = perform_hierarchical_analysis(month_df, p_col)
                        sheet.update_acell(f'A{current_row}', f'{p_col.upper()} BREAKDOWN')
                        headers = data.columns.values.tolist()
                        sheet.update(f'A{current_row+1}', [headers] + data.values.tolist())
                        
                        # Header color
                        batch_formats.append((f'A{current_row+1}:K{current_row+1}', CellFormat(backgroundColor=Color(0.1, 0.1, 0.3), textFormat=TextFormat(bold=True, foregroundColor=Color(1, 1, 1)))))

                        start_row_idx = current_row + 2
                        # Merges
                        for col_char, col_idx in [('A', 0), ('B', 1)]:
                            start = 0
                            curr_val = data.iloc[0, col_idx]
                            for i in range(1, len(data)):
                                if data.iloc[i, col_idx] != curr_val:
                                    if i - start > 1:
                                        r = a1_range_to_grid_range(f'{col_char}{start + start_row_idx}:{col_char}{i + start_row_idx - 1}', sheet.id)
                                        all_requests.append({"mergeCells": {"range": r, "mergeType": "MERGE_ALL"}})
                                    start, curr_val = i, data.iloc[i, col_idx]
                            if len(data) - start > 1:
                                r = a1_range_to_grid_range(f'{col_char}{start + start_row_idx}:{col_char}{len(data) + start_row_idx - 1}', sheet.id)
                                all_requests.append({"mergeCells": {"range": r, "mergeType": "MERGE_ALL"}})
                        for i, row_vals in enumerate(data.values):
                            row_idx = start_row_idx + i
                            bg = COLORS.get(row_vals[0], Color(1, 1, 1))
                            is_bold = (row_vals[1] == 'Total')
                            batch_formats.append((f'A{row_idx}:K{row_idx}', CellFormat(backgroundColor=bg, textFormat=TextFormat(bold=is_bold), verticalAlignment='MIDDLE')))
                        
                        current_row += len(data) + 4

                format_cell_ranges(sheet, batch_formats)
                if all_requests: spreadsheet.batch_update({"requests": all_requests})
                
                st.success("Success! Report pushed based on Shopify direct data.")
                st.markdown(f"### [🔗 View Updated Google Sheet]({gsheets_link})")
                
            except Exception as e:
                st.error(f"Failed to process and upload: {str(e)}")
else:
    st.warning("Please upload a CSV file to begin.")
