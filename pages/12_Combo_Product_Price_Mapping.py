import streamlit as st
import pandas as pd
import os
from api.auth_utils import check_auth

check_auth()

st.markdown("""
    <style>
    .stDataFrame {
        margin-top: 1.5rem;
    }
    .metric-container {
        background: rgba(22, 27, 34, 0.7);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(197, 160, 89, 0.2);
        border-left: 4px solid #C5A059;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        color: #FFFFFF;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    </style>
""", unsafe_allow_html=True)

st.title("Combo Product Price Mapping")
st.markdown("Search for a product to find which combos it belongs to, with pricing and status details.")

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_PATH = os.path.join(_BASE_DIR, "assets", "ComboProduct.csv")

@st.cache_data
def load_data():
    if not os.path.exists(FILE_PATH):
        return None
    for enc in ("utf-8", "ISO-8859-1", "windows-1252"):
        try:
            df = pd.read_csv(FILE_PATH, encoding=enc)
            df.columns = df.columns.str.strip()
            return df
        except UnicodeDecodeError:
            continue
    return None

with st.spinner("Loading product data..."):
    df = load_data()

if df is None:
    st.error(f"File not found: `{FILE_PATH}`. Please ensure ComboProduct.csv is in the assets folder.")
    st.stop()

REQUIRED = ["Product Name", "Combo Name", "Parent SKU Code", "Child SKU Code",
            "Product ID", "MRP Parent SKU", "MRP Child SKU", "Status"]
missing = [c for c in REQUIRED if c not in df.columns]
if missing:
    st.error(f"Missing columns in ComboProduct.csv: {', '.join(missing)}")
    with st.expander("Available columns"):
        st.write(df.columns.tolist())
    st.stop()

# ── Filters ───────────────────────────────────────────────────────────────────
all_statuses = sorted(df["Status"].dropna().unique().tolist())

filter_col, search_col = st.columns([1, 2])

with filter_col:
    selected_statuses = st.multiselect(
        "Filter by Status:",
        options=all_statuses,
        default=all_statuses,
        help="Show only products with the selected status(es).",
    )

status_df = df[df["Status"].isin(selected_statuses)] if selected_statuses else df.iloc[0:0]

product_names = sorted(status_df["Product Name"].dropna().unique().tolist())

with search_col:
    selected_products = st.multiselect(
        "Select Product Name(s):",
        options=product_names,
        placeholder="Type or select a product...",
        help="Choose one or more products to see their combo mappings.",
    )

# ── Results ───────────────────────────────────────────────────────────────────
if not selected_statuses:
    st.info("Select at least one Status above to begin.")
elif not selected_products:
    st.info("Select at least one product name to view its combo mapping.")
else:
    result = status_df[status_df["Product Name"].isin(selected_products)]
    display = result[[
        "Product ID", "Product Name",
        "Combo Name", "Parent SKU Code", "MRP Parent SKU",
        "Child SKU Code", "MRP Child SKU",
        "Status"
    ]].reset_index(drop=True)

    st.markdown("### Mapping Results")
    st.markdown(
        f"<div class='metric-container'>Found <b>{len(display)}</b> combo mapping(s) for the selected product(s).</div>",
        unsafe_allow_html=True
    )

    st.dataframe(display, use_container_width=True)

    st.download_button(
        label="📥 Download Results as CSV",
        data=display.to_csv(index=False).encode("utf-8"),
        file_name="combo_mapping_results.csv",
        mime="text/csv",
        use_container_width=True,
    )
