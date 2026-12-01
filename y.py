import streamlit as st
import gspread

st.set_page_config(page_title="Campus Bike Rental", page_icon="🚲", layout="centered")

ADMIN_PIN = "yiga"
SHEET_URL = "https://docs.google.com/spreadsheets/d/1ZQn-23EtGZjAtPrS3gOx2_ZN4-jP3P1IGcBeUPO1SnQ/edit?gid=0#gid=0"

# Connect to Google Sheets once and reuse the connection
@st.cache_resource
def get_worksheet():
    if "gcp_service_account" in st.secrets:
        gc = gspread.service_account_from_dict(st.secrets["gcp_service_account"])
    else:
        gc = gspread.service_account(filename="P:/credentials.json")
    return gc.open_by_url(SHEET_URL).sheet1

ws = get_worksheet()

st.title("🚲 Campus Bike Availability")
st.caption("Live bicycle availability across campus")

# Refresh button so students can pull the latest numbers anytime
if st.button("🔄 Refresh Availability"):
    st.rerun()

# Sidebar for Staff / Admin Controls
with st.sidebar:
    st.header("Staff Controls")
    pin = st.text_input("Enter Admin PIN", type="password")
    is_admin = (pin == ADMIN_PIN)
    if pin and not is_admin:
        st.error("Wrong PIN")
    elif is_admin:
        st.success("Admin mode unlocked")

# Read current rows from Google Sheets (Row 1 is headers, Rows 2-5 are zones)
rows = ws.get_all_records()

for idx, row in enumerate(rows, start=2):
    zone = row["Zone"]
    count = int(row["Bikes"])

    with st.container(border=True):
        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader(zone)
            if count > 0:
                st.success(f"{count} bike(s) available")
            else:
                st.error("No bikes available")

        with col2:
            if is_admin:
                if st.button("Pick Up (-1)", key=f"pick_{zone}", disabled=(count == 0), use_container_width=True):
                    ws.update_cell(idx, 2, count - 1)
                    st.rerun()

                if st.button("Drop Off (+1)", key=f"drop_{zone}", use_container_width=True):
                    ws.update_cell(idx, 2, count + 1)
                    st.rerun()
