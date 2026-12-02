import streamlit as st
import gspread

st.set_page_config(page_title="Campus Bike Rental", page_icon="🚲", layout="centered")

ADMIN_PIN = "1234"
SHEET_URL = "https://docs.google.com/spreadsheets/d/1ZQn-23EtGZjAtPrS3gOx2_ZN4-jP3P1IGcBeUPO1SnQ/edit"


@st.cache_resource
def get_spreadsheet():
  if "gcp_service_account" in st.secrets:
    gc = gspread.service_account_from_dict(st.secrets["gcp_service_account"])
  else:
    gc = gspread.service_account(filename="P:/credentials.json")
  return gc.open_by_url(SHEET_URL)


sh = get_spreadsheet()
zones_ws = sh.worksheet("Zones")
bikes_ws = sh.worksheet("Bikes")

st.title("🚲 Campus Bike Availability")
st.caption("Live cycles by stand — Male (Normal) & Ladies (Step-through)")

if st.button("🔄 Refresh Availability"):
  st.rerun()

with st.sidebar:
  st.header("Staff Controls")
  pin = st.text_input("Enter Admin PIN", type="password")
  is_admin = pin == ADMIN_PIN
  if pin and not is_admin:
    st.error("Wrong PIN")
  elif is_admin:
    st.success("Admin mode unlocked")

zones_data = zones_ws.get_all_records()
bikes_records = bikes_ws.get_all_records()

# Track each bike's exact row number in Google Sheets (Row 1 is header -> start=2)
bikes_with_row = []
for sheet_row, b in enumerate(bikes_records, start=2):
  bikes_with_row.append({
      "row": sheet_row,
      "bike_id": str(b.get("Bike ID", "")).strip(),
      "bike_type": str(b.get("Type", "")).strip(),
      "zone": str(b.get("Zone", "")).strip(),
      "status": str(b.get("Status", "Available")).strip(),
  })

for z in zones_data:
  zone_name = str(z.get("Zone", "")).strip()

  available_here = [
      b
      for b in bikes_with_row
      if b["zone"] == zone_name and b["status"].lower() == "available"
  ]

  with st.container(border=True):
    st.subheader(zone_name)

    if available_here:
      st.success(f"{len(available_here)} cycle(s) available here")
      for bike in available_here:
        icon = "🚴" if "male" in bike["bike_type"].lower() else "🚲"
        st.markdown(f"{icon} **{bike['bike_id']}** — {bike['bike_type']}")
    else:
      st.error("No cycles available here right now")

    if is_admin:
      st.divider()
      # Pick up an available bike from this zone
      if available_here:
        pick_options = {
            f"{b['bike_id']} ({b['bike_type']})": b for b in available_here
        }
        selected_pick_label = st.selectbox(
            "Select cycle to Pick Up",
            options=list(pick_options.keys()),
            key=f"pick_select_{zone_name}",
        )
        if st.button(
            "Confirm Pick Up",
            key=f"pick_btn_{zone_name}",
            use_container_width=True,
        ):
          chosen = pick_options[selected_pick_label]
          # Column 4 is Status
          bikes_ws.update_cell(chosen["row"], 4, "In Use")
          st.rerun()

      # Drop off any bike (either currently In Use or moved from another zone) into this zone
      droppable_bikes = [
          b
          for b in bikes_with_row
          if not (b["zone"] == zone_name and b["status"].lower() == "available")
      ]
      if droppable_bikes:
        drop_options = {
            f"{b['bike_id']} ({b['bike_type']}) — from {b['zone']} [{b['status']}]": b
            for b in droppable_bikes
        }
        selected_drop_label = st.selectbox(
            "Select cycle to Drop Off here",
            options=list(drop_options.keys()),
            key=f"drop_select_{zone_name}",
        )
        if st.button(
            "Confirm Drop Off Here",
            key=f"drop_btn_{zone_name}",
            use_container_width=True,
        ):
          chosen = drop_options[selected_drop_label]
          # Column 3 is Zone, Column 4 is Status
          bikes_ws.update_cell(chosen["row"], 3, zone_name)
          bikes_ws.update_cell(chosen["row"], 4, "Available")
          st.rerun()
