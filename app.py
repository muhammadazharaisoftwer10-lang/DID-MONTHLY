# streamlit_market_visit_app.py
# Streamlit Market Visit Report - Dark Professional Theme
# Features:
# - Add new market visit entries (fields from user's PDF)
# - View, search, filter entries
# - Export to CSV / Excel
# - Persistent storage (saves to ./data/market_visits.csv)
# - Stylish dark theme + custom CSS

import streamlit as st
import pandas as pd
import datetime
import os
from io import BytesIO

# ----- Page config -----
st.set_page_config(page_title="Market Visit Report", layout="wide", initial_sidebar_state="expanded")

# ----- Stylish Company Logo -----
st.markdown("""
<style>
.header-container {
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(90deg, #0f766e, #0b1220);
    padding: 15px;
    border-radius: 14px;
    box-shadow: 0px 3px 15px rgba(0,0,0,0.4);
}
.header-logo {
    height: 60px;
    margin-right: 15px;
    border-radius: 10px;
    box-shadow: 0 0 10px #06b6d4;
}
.header-title {
    font-size: 32px;
    font-weight: 700;
    color: white;
    letter-spacing: 1px;
    text-shadow: 0px 0px 10px rgba(6,182,212,0.6);
}
</style>

<div class="header-container">
    <img src="https://upload.wikimedia.org/wikipedia/commons/a/ab/Logo_TV_2022.svg" class="header-logo">
    <div class="header-title">Meher Traders — Market Visit Report</div>
</div>
""", unsafe_allow_html=True)

# ----- Ensure data folder -----
DATA_DIR = "./data"
DATA_FILE = os.path.join(DATA_DIR, "market_visits.csv")
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR, exist_ok=True)

# ----- Styling (dark professional) -----
st.markdown("""
<style>
:root {
  --primary: #0f766e;
  --accent: #06b6d4;
  --bg: #0b1220;
  --card: #0f1724;
  --muted: #94a3b8;
}
...
</style>
""", unsafe_allow_html=True)


# ----- Utility functions -----

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            df = pd.read_csv(DATA_FILE, parse_dates=["Date"])
            return df
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


def save_data(df: pd.DataFrame):
    df.to_csv(DATA_FILE, index=False)


def to_excel_bytes(df: pd.DataFrame):
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="MarketVisits")
    return buffer.getvalue()

# ----- App main -----

st.title("📝 Market Visit Report — Dark Professional")
st.markdown("Use this app to record and manage market visit entries. Quick, clean and exportable.")

# Load data
df = load_data()
if df.empty:
    df = pd.DataFrame(columns=[
        "Date", "Shop Name", "Concern Person", "Mobile #", "Category", "City/Area", "Remarks",
        "Order_CD70", "Order_CG125", "Order_CD100", "Order_82Link", "Order_84Link"
    ])

# Layout: left form, right table / controls
left, right = st.columns([1, 2])

with left:
    with st.container():
        st.markdown("""<div class='section-card'><h3 style='margin-bottom:6px'>Add New Entry</h3></div>""", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            date = st.date_input("Date", value=datetime.date.today())
            shop = st.text_input("Shop Name")
            contact = st.text_input("Concern Person")
            mobile = st.text_input("Mobile #")
        with col2:
            category = st.selectbox("Category", ["Retail", "Wholesale", "Distributor", "Repair", "Other"], index=0)
            city = st.text_input("City/Area")
            remarks = st.text_area("Remarks", height=110)

        st.markdown("**Orders (tick if order placed)**")
        ocol1, ocol2, ocol3 = st.columns(3)
        with ocol1:
            cd70 = st.checkbox("CD70")
            cg125 = st.checkbox("CG125")
        with ocol2:
            cd100 = st.checkbox("CD100")
            link82 = st.checkbox("82Link")
        with ocol3:
            link84 = st.checkbox("84Link")

        if st.button("➕ Add Entry"):
            new = {
                "Date": pd.to_datetime(date).date(),
                "Shop Name": shop,
                "Concern Person": contact,
                "Mobile #": mobile,
                "Category": category,
                "City/Area": city,
                "Remarks": remarks,
                "Order_CD70": int(cd70),
                "Order_CG125": int(cg125),
                "Order_CD100": int(cd100),
                "Order_82Link": int(link82),
                "Order_84Link": int(link84)
            }
            df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
            save_data(df)
            st.success("Entry added and saved ✅")

with right:
    st.markdown("""<div class='section-card'><h3 style='margin-bottom:6px'>Saved Entries</h3></div>""", unsafe_allow_html=True)

    # Filters
    fcol1, fcol2, fcol3, fcol4 = st.columns([1,1,1,2])
    with fcol1:
        date_from = st.date_input("From", value=(datetime.date.today() - datetime.timedelta(days=30)))
    with fcol2:
        date_to = st.date_input("To", value=datetime.date.today())
    with fcol3:
        search_shop = st.text_input("Shop contains")
    with fcol4:
        category_filter = st.selectbox("Category (All)", options=["All"] + ["Retail", "Wholesale", "Distributor", "Repair", "Other"], index=0)

    # Apply filters
    try:
        filtered = df.copy()
        filtered["Date"] = pd.to_datetime(filtered["Date"]).dt.date
        filtered = filtered[(filtered["Date"] >= date_from) & (filtered["Date"] <= date_to)]
        if search_shop:
            filtered = filtered[filtered["Shop Name"].str.contains(search_shop, case=False, na=False)]
        if category_filter != "All":
            filtered = filtered[filtered["Category"] == category_filter]
    except Exception:
        filtered = df.copy()

    st.write(f"Showing **{len(filtered)}** entries")
    st.dataframe(filtered.reset_index(drop=True))

    # Export / actions
    cola, colb, colc = st.columns([1,1,1])
    with cola:
        if not filtered.empty:
            csv = filtered.to_csv(index=False).encode('utf-8')
            st.download_button("⬇️ Download CSV", data=csv, file_name="market_visits.csv", mime="text/csv")
    with colb:
        if not filtered.empty:
            xls = to_excel_bytes(filtered)
            st.download_button("⬇️ Download Excel", data=xls, file_name="market_visits.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with colc:
        if st.button("🧹 Clear All Entries"):
            st.warning("This will delete all saved entries forever. Proceed?")
            if st.button("Yes — Delete all now"):
                df = pd.DataFrame(columns=df.columns)
                save_data(df)
                st.experimental_rerun()

# Footer / tips
st.markdown("---")
st.caption("Tip: Data is stored on the server in ./data/market_visits.csv. Change styling in the code or add custom fields as needed.")

# Optional: show raw data for debugging (collapsed)
with st.expander("Raw data (for admin)"):
    st.write(df)
