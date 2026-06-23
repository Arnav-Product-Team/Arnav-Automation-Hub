import streamlit as st
import pandas as pd
import io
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
        <h1 class="header-title">MATRIX REPORTING</h1>
        <p class="header-subtitle">Category vs Channel performance analysis engine.</p>
    </div>
""", unsafe_allow_html=True)

# Technical KPI List
st.markdown('''
    <div class="kpi-container">
        <div class="kpi-item">
            <div class="kpi-label">Channel Coverage</div>
            <div class="kpi-value">Omni-Channel</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Analysis Depth</div>
            <div class="kpi-value">Category-Level</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Reporting Frequency</div>
            <div class="kpi-value">Monthly Batch</div>
        </div>
    </div>
''', unsafe_allow_html=True)

st.write("### Matrix Performance Engine")
st.write("Complete pipeline for monthly performance check across categories and sales channels.")

# State Management for Steps
if 's4_step1_df' not in st.session_state: st.session_state.s4_step1_df = None
if 's4_step2_df' not in st.session_state: st.session_state.s4_step2_df = None
if 's4_step3_df' not in st.session_state: st.session_state.s4_step3_df = None

tabs = st.tabs(["Step 1: Shopify Merge", "Step 2: Gokwik Split", "Step 3: Data Mapping", "Step 4: Category Assignment", "Step 5: Channel Matrix Report"])

# --- STEP 1: SHOPIFY MERGE ---
with tabs[0]:
    st.header("Step 1: Merge Shopify Orders")
    st.info("Upload multiple 'orders_export_*.csv' files from Shopify.")
    
    shopify_files = st.file_uploader("Upload Shopify CSVs", type=["csv"], accept_multiple_files=True, key="s4_shopify_uploader")
    
    if st.button("Merge Shopify Files", key="s4_btn_step1"):
        if shopify_files:
            df_list = [pd.read_csv(f) for f in shopify_files]
            merged_shopify = pd.concat(df_list, ignore_index=True)
            st.session_state.s4_step1_df = merged_shopify
            st.success(f"Merged {len(shopify_files)} files! Total rows: {len(merged_shopify)}")
            st.dataframe(merged_shopify.head())
            
            csv = merged_shopify.to_csv(index=False).encode('utf-8')
            st.download_button("Download Merged Shopify Data", csv, "shopify_merged_data.csv", "text/csv")
        else:
            st.error("Please upload at least one Shopify CSV.")

# --- STEP 2: GOKWIK SPLIT ---
with tabs[1]:
    st.header("Step 2: Process Gokwik Data")
    st.info("Split product names (separated by '|') into individual rows.")
    
    gokwik_file = st.file_uploader("Upload Raw Gokwik Data", type=["csv"], key="s4_gokwik_uploader")
    
    if st.button("Process Gokwik Split", key="s4_btn_step2"):
        if gokwik_file:
            df = pd.read_csv(gokwik_file)
            rows = []
            for i in range(len(df)):
                current_row = df.iloc[i]
                product_names = str(current_row['Product Name']).split('|')
                for name in product_names:
                    new_row = current_row.copy()
                    new_row['Product Name'] = name.strip()
                    rows.append(new_row)
            
            processed_gokwik = pd.DataFrame(rows)
            st.session_state.s4_step2_df = processed_gokwik
            st.success(f"Gokwik data processed! New row count: {len(processed_gokwik)}")
            st.dataframe(processed_gokwik.head())
            
            csv = processed_gokwik.to_csv(index=False).encode('utf-8')
            st.download_button("Download Processed Gokwik Data", csv, "Gokwik_revenue_processed.csv", "text/csv")
        else:
            st.error("Please upload a Gokwik CSV.")

# --- STEP 3: DATA MAPPING ---
with tabs[2]:
    st.header("Step 3: Merge Gokwik & Shopify")
    st.info("Sequence-based pairing (1st Gokwik product with 1st Shopify product) per order.")
    
    col1, col2 = st.columns(2)
    with col1:
        s3_gokwik = st.file_uploader("Upload Processed Gokwik", type=["csv"], key="s4_s3_gokwik")
    with col2:
        s3_shopify = st.file_uploader("Upload Merged Shopify", type=["csv"], key="s4_s3_shopify")
    
    if st.button("Merge Data Sets", key="s4_btn_step3"):
        if s3_gokwik and s3_shopify:
            df_g = pd.read_csv(s3_gokwik)
            df_s = pd.read_csv(s3_shopify)
            
            # Cleaning join columns
            df_g['Shopify Order Name'] = df_g['Shopify Order Name'].astype(str).str.strip()
            df_s['Name'] = df_s['Name'].astype(str).str.strip()
            
            # Sequence numbers per order
            df_g['row_num'] = df_g.groupby('Shopify Order Name').cumcount()
            df_s['row_num'] = df_s.groupby('Name').cumcount()
            
            merged_df = pd.merge(
                df_g, df_s,
                left_on=['Shopify Order Name', 'row_num'],
                right_on=['Name', 'row_num'],
                how='left'
            ).drop(columns=['row_num'])
            
            st.session_state.s4_step3_df = merged_df
            st.success("Data mapping complete!")
            st.dataframe(merged_df.head())
            
            csv = merged_df.to_csv(index=False).encode('utf-8')
            st.download_button("Download Complete Mapped Data", csv, "Complete_Revenue_Mapped.csv", "text/csv")
        else:
            st.error("Please upload both files.")

# --- STEP 4: CATEGORY ASSIGNMENT ---
with tabs[3]:
    st.header("Step 4: Manage Category Mapping")
    st.markdown("""
    ### Instructions:
    1. **Download** the master `mapping.csv` below.
    2. **Apply VLOOKUP** or use the **Automated** tool below to add the 'Category' column to your Step 3 file.
    """)
    
    try:
        with open("assets/mapping.csv", "rb") as f:
            template_csv = f.read()
        st.download_button("📥 Download Master Mapping File", template_csv, "mapping.csv", "text/csv")
    except:
        st.warning("Mapping file not found in assets.")

    st.divider()
    st.subheader("Automated VLOOKUP")
    
    auto_step3 = st.file_uploader("Upload Step 3 Output", type=["csv"], key="s4_auto_s3")
    auto_map = st.file_uploader("Upload Mapping CSV", type=["csv"], key="s4_auto_map")
    
    if st.button("Run Auto-VLOOKUP", key="s4_btn_autov"):
        if auto_step3 and auto_map:
            s3 = pd.read_csv(auto_step3)
            mp = pd.read_csv(auto_map)
            result = pd.merge(s3, mp[['Product Name', 'Category']], on='Product Name', how='left')
            st.success("Automated mapping applied!")
            st.dataframe(result.head())
            csv = result.to_csv(index=False).encode('utf-8')
            st.download_button("Download Enriched Data", csv, "Enriched_Revenue_Data.csv", "text/csv")
        else:
            st.error("Upload both files.")

# --- STEP 5: FINAL MATRIX REPORT ---
with tabs[4]:
    st.header("Step 5: Generate Category/Channel Matrix")
    st.info("Upload the final enriched file to generate the multi-channel matrix report.")
    
    final_input = st.file_uploader("Upload Enriched Data", type=["csv"], key="s4_final_uploader")
    
    if st.button("Generate Matrix Report", key="s4_btn_final"):
        if final_input:
            df = pd.read_csv(final_input, low_memory=False)
            
            # Processing
            df['Created At'] = pd.to_datetime(df['Created At'], dayfirst=True, errors='coerce')
            df['Lineitem price'] = pd.to_numeric(df['Lineitem price'], errors='coerce').fillna(0)
            df['Lineitem quantity'] = pd.to_numeric(df['Lineitem quantity'], errors='coerce').fillna(0)
            df['Calculated_Revenue'] = df['Lineitem price'] * df['Lineitem quantity']
            
            # Use all data in the file (no manual date filter)
            df_filtered = df.copy()
            
            # UTM Mapping
            utm_mapping = {
                '8.90E+12': 'Direct', 'Adyogi - an': 'Direct', 'Adyogi - fb': 'Meta', 
                'Adyogi - google-performancemax': 'Google', 'Adyogi - ig': 'Meta', 
                'Adyogi - th': 'Meta', 'Adyogi - {{site_source_name}}': 'Meta',
                'Adyogi - {{site_source_name}}-google-performancemax': 'Google',
                'CRM': 'CRM', 'Cashkaro': 'Affiliates', 'Meta': 'Meta', 
                'Partnership': 'Partnerships', 'affiliate': 'Affiliates', 
                'affiliates': 'Affiliates', 'an': 'Direct', 'crm': 'CRM', 
                'crn': 'CRM', 'direct': 'Direct', 'facebook': 'Meta', 'fb': 'Meta', 
                'google': 'Google', 'grabon': 'Affiliates', 'hamburger': 'Direct', 
                'ig': 'Meta', 'kwikengage': 'CRM', 'manifest': 'Direct', 'meta': 'Meta', 
                'nan': 'Direct', 'partnership': 'Partnerships', 'pwa': 'CRM', 
                'smile_rewards': 'Direct', 'social_brand': 'Direct', 'th': 'Direct', 
                'wa': 'CRM', '{{Meta}}': 'Meta', '{{site_source_name}}': 'Meta'
            }

            def get_ssource(row):
                src = str(row.get('Utm Source', '')).strip()
                med = str(row.get('Utm Medium', '')).strip()
                label = f"Adyogi - {med}" if src.lower() == 'adyogi' else src
                return utm_mapping.get(label, 'Direct')

            df_filtered['SSource'] = df_filtered.apply(get_ssource, axis=1)

            # Categories and Channels
            categories_list = [
                "Pleasure Mix", "Other Condoms", "Delay Spray", "Massager", 
                "Men's Supplements", "Lubes", "Playthings", "Playkits", 
                "Combos", "Women's Supplements"
            ]
            target_channels = ['Meta', 'Google', 'CRM', 'Affiliates', 'Partnerships', 'Direct']
            
            summary_list = []
            for cat in categories_list:
                cat_data = df_filtered[df_filtered['Category'] == cat]
                row_entry = {'Category': cat}
                
                for channel in target_channels:
                    channel_data = cat_data[cat_data['SSource'] == channel]
                    
                    total_rev = channel_data['Calculated_Revenue'].sum()
                    total_qty = channel_data['Lineitem quantity'].sum()
                    
                    row_entry[f'{channel}_Rev'] = round(total_rev, 2)
                    row_entry[f'{channel}_Qty'] = int(total_qty)
                
                summary_list.append(row_entry)

            final_report = pd.DataFrame(summary_list)
            
            # Organize columns
            ordered_cols = ['Category']
            for chan in target_channels:
                ordered_cols.append(f'{chan}_Rev')
                ordered_cols.append(f'{chan}_Qty')
            
            final_report = final_report[ordered_cols]
            
            st.success("Matrix Report Generated Successfully!")
            st.subheader("📊 Category vs Channel Performance")
            st.dataframe(final_report)
            
            csv = final_report.to_csv(index=False).encode('utf-8')
            st.download_button("Download Matrix Report", csv, "Category_Channel_Matrix_Report.csv", "text/csv")
            
        else:
            st.error("Please upload the enriched data file.")
