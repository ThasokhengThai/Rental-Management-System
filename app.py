import streamlit as st
import pandas as pd
from models.vehicle import Car, Motorcycle
from models.customer import Customer
from services.rental_system import RentalSystem
from utils.storage import Storage

# --- PAGE SETUP ---
st.set_page_config(page_title="Rental Management System", page_icon="🚗", layout="wide")

# --- INITIALIZE BACKEND & STORAGE ---
if "storage" not in st.session_state:
    st.session_state.storage = Storage()
    st.session_state.system = RentalSystem()
    try:
        st.session_state.storage.load_all(st.session_state.system)
    except KeyError:
        st.session_state.system = RentalSystem()
        st.session_state.storage.save_all(st.session_state.system)

    if not st.session_state.system.get_all_vehicles():
        st.session_state.system.add_vehicle(Car("C01", "Toyota", "Camry", 45.0, 5))
        st.session_state.system.add_vehicle(Car("C02", "Tesla", "Model 3", 75.0, 5))
        st.session_state.system.add_vehicle(Car("C03", "Jeep", "Wrangler", 85.0, 5))
        st.session_state.system.add_vehicle(Motorcycle("M01", "Honda", "Click", 10.0, 125))
        st.session_state.system.add_vehicle(Motorcycle("M02", "Vespa", "Primavera", 20.0, 150))
        st.session_state.system.add_vehicle(Motorcycle("M03", "Honda", "Super Cub", 16.0, 125))
        st.session_state.storage.save_all(st.session_state.system)

    if not st.session_state.system.get_all_customers():
        st.session_state.system.add_customer(Customer("CU01", "Sokha", "012345678", "ID-112233", "DL-1001"))
        st.session_state.system.add_customer(Customer("CU02", "Dara", "098765432", "ID-445566", ""))
        st.session_state.system.add_customer(Customer("CU03", "Jennie Kim", "012345999", "ID-778899", "DL-2002"))
        st.session_state.storage.save_all(st.session_state.system)

system = st.session_state.system
storage = st.session_state.storage

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("🚗 Rental Management System")
st.sidebar.caption("Fleet & Booking Portal")
menu = st.sidebar.radio("Navigation", ["Dashboard", "Fleet Management", "Rent & Return", "Customers"])

# --- HEADER ---
st.title("🚗 Vehicle Rental Management System")
st.write("Manage cars, motorcycles, customers, and bookings easily.")
st.divider()

# --- 1. DASHBOARD ---
if menu == "Dashboard":
    stats = system.get_dashboard_stats()
    all_vehicles = system.get_all_vehicles()
    avail_cars = sum(1 for v in all_vehicles if v.to_dict()["type"] == "Car" and v.is_available)
    avail_bikes = sum(1 for v in all_vehicles if v.to_dict()["type"] == "Motorcycle" and v.is_available)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🚗 Available Cars", avail_cars)
    col2.metric("🛵 Available Motorcycles", avail_bikes)
    col3.metric("✨ Active Rentals", stats["active_rentals"])
    col4.metric("💰 Total Revenue", f"${stats['total_revenue']:,.2f}")

    st.subheader("📋 Recent Rental Activity")
    rentals_data = [r.to_dict() for r in system.get_all_rentals()]
    if rentals_data:
        st.dataframe(pd.DataFrame(rentals_data), use_container_width=True, hide_index=True)
    else:
        st.info("No rentals recorded yet. Go to Rent & Return to create your first booking.")

# --- 2. FLEET MANAGEMENT ---
elif menu == "Fleet Management":
    st.subheader("🚘 Fleet Management")
    with st.expander("➕ Add New Vehicle"):
        with st.form("add_vehicle_form", clear_on_submit=True):
            c1, c2, c3, c4, c5 = st.columns([1, 1, 1.5, 1.5, 1])
            v_type = c1.selectbox("Type", ["Car", "Motorcycle"])
            v_num = c2.text_input("Plate / ID", placeholder="e.g. C04")
            v_brand = c3.text_input("Brand", placeholder="e.g. Toyota")
            v_model = c4.text_input("Model", placeholder="e.g. Prius")
            v_rent = c5.number_input("Daily Rent ($)", min_value=1.0, value=25.0, step=1.0)
            v_extra = st.number_input("Seats (for Car) or Engine CC (for Motorcycle)", min_value=1, value=4, step=1)

            if st.form_submit_button("Add Vehicle", type="primary"):
                try:
                    if not v_num.strip() or not v_brand.strip() or not v_model.strip():
                        st.error("Please fill in Plate/ID, Brand, and Model.")
                    else:
                        if v_type == "Car":
                            new_v = Car(v_num.strip(), v_brand.strip(), v_model.strip(), float(v_rent), int(v_extra))
                        else:
                            new_v = Motorcycle(v_num.strip(), v_brand.strip(), v_model.strip(), float(v_rent), int(v_extra))
                        system.add_vehicle(new_v)
                        storage.save_all(system)
                        st.success(f"Added {v_brand} {v_model}!")
                        st.rerun()
                except ValueError as e:
                    st.error(str(e))

    f1, f2, f3 = st.columns([2, 1, 1])
    search_query = f1.text_input("🔍 Search vehicle by brand, model, or ID...")
    type_filter = f2.selectbox("Filter by Type", ["All", "Car", "Motorcycle"])
    only_available = f3.checkbox("Available Only")

    searched = system.search_vehicles(search_query)
    filtered = []
    for v in searched:
        v_dict = v.to_dict()
        if type_filter != "All" and v_dict["type"] != type_filter:
            continue
        if only_available and not v.is_available:
            continue
        filtered.append(v_dict)

    cols = st.columns(3)
    for idx, v in enumerate(filtered):
        with cols[idx % 3]:
            with st.container(border=True):
                icon = "🚗" if v["type"] == "Car" else "🛵"
                extra_label = f'{v["extra"]} Seats' if v["type"] == "Car" else f'{v["extra"]} CC'
                st.caption(f'{v["type"]} • {extra_label}')
                st.subheader(f'{icon} {v["brand"]} {v["model"]}')
                st.write(f'**ID:** {v["num"]} | **Rate:** ${v["rent"]:.2f} / day')
                if v["is_available"]:
                    st.success("Ready to Rent")
                else:
                    st.error("Currently Out")

# --- 3. RENT & RETURN ---
elif menu == "Rent & Return":
    st.subheader("🔑 Rent & Return")
    tab1, tab2 = st.tabs(["New Rental", "Return Vehicle"])

    with tab1:
        avail_vehicles = system.get_available_vehicles()
        all_customers = system.get_all_customers()

        if not avail_vehicles:
            st.warning("No vehicles are currently available.")
        elif not all_customers:
            st.warning("Please add a customer first in the Customers tab.")
        else:
            with st.form("rent_form"):
                cust_options = {f'{c.name} ({c.customer_id}) - License: {"Yes" if c.has_license() else "None"}': c.customer_id for c in all_customers}
                selected_cust_label = st.selectbox("Select Customer", list(cust_options.keys()))
                veh_options = {f'{v.brand} {v.model} [{v.num}] (${v.to_dict()["rent"]:.2f}/day)': v for v in avail_vehicles}
                selected_v_label = st.selectbox("Select Available Vehicle", list(veh_options.keys()))

                c1, c2 = st.columns(2)
                days = c1.number_input("Rental Days", min_value=1, max_value=60, value=1)
                pay_status = c2.selectbox("Payment Status", ["Paid", "Unpaid"])

                chosen_v = veh_options[selected_v_label]
                st.info(f'Estimated Base Total: **${chosen_v.to_dict()["rent"] * days:,.2f}** (Note: Cars require a customer with a driver\'s license)')


                if st.form_submit_button("Confirm Rental", type="primary"):
                    try:
                        new_rid = f"R{len(system.get_all_rentals()) + 1:03d}"
                        cust_id = cust_options[selected_cust_label]
                        rental = system.rent_vehicle(new_rid, cust_id, chosen_v.num, int(days), pay_status)
                        storage.save_all(system)
                        st.success(f"Rental {rental.rental_id} confirmed! Total Cost: ${rental.total_cost:.2f}")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

    with tab2:
        active_list = system.get_active_rentals()
        if not active_list:
            st.info("No active rentals to return.")
        else:
            rental_options = {f'{r.rental_id} - {r.customer.name} ({r.vehicle.brand} {r.vehicle.model})': r.rental_id for r in active_list}
            selected_r_label = st.selectbox("Select Active Rental", list(rental_options.keys()))
            late_days = st.number_input("Late Days (0 if returned on time)", min_value=0, max_value=60, value=0)

            if st.button("Mark as Returned", type="primary"):
                try:
                    rid = rental_options[selected_r_label]
                    final_cost = system.return_vehicle(rid, int(late_days))
                    storage.save_all(system)
                    st.success(f"Vehicle returned! Final Total Cost: ${final_cost:.2f}")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

# --- 4. CUSTOMERS ---
elif menu == "Customers":
    st.subheader("👥 Customers")
    with st.expander("➕ Add New Customer"):
        with st.form("add_cust_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            c_id = c1.text_input("Customer ID", placeholder="e.g. CU04")
            c_name = c2.text_input("Full Name", placeholder="e.g. Rose Park")
            c3, c4, c5 = st.columns(3)
            c_phone = c3.text_input("Phone Number", placeholder="e.g. 012345678")
            c_id_card = c4.text_input("National ID / Passport", placeholder="e.g. ID-998877")
            c_license = c5.text_input("Driver License (leave blank if none)", placeholder="e.g. DL-3003")

            if st.form_submit_button("Save Customer", type="primary"):
                try:
                    if not c_id.strip() or not c_name.strip():
                        st.error("Customer ID and Full Name are required.")
                    else:
                        new_c = Customer(c_id.strip(), c_name.strip(), c_phone.strip(), c_id_card.strip(), c_license.strip())
                        system.add_customer(new_c)
                        storage.save_all(system)
                        st.success(f"Customer {c_name} saved!")
                        st.rerun()
                except ValueError as e:
                    st.error(str(e))

    cust_data = [c.to_dict() for c in system.get_all_customers()]
    if cust_data:
        st.dataframe(pd.DataFrame(cust_data), use_container_width=True, hide_index=True)
