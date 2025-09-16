\
import streamlit as st
import pandas as pd
from db import get_engine, get_session, get_reflected_base
from crud import CRUD
from utils import to_df, notify_success, notify_error

st.header("🧑‍🤝‍🧑 Customers")

engine = get_engine()
Base = get_reflected_base(engine)
sess = get_session(engine)

Customer = Base.classes.customers
crud = CRUD(sess, Customer)

st.subheader("List / Search")
with st.form("search_cust", clear_on_submit=False):
    name = st.text_input("Customer Name (supports %)", "")
    active = st.selectbox("Active?", ["Any", "1", "0"], 0)
    limit = st.number_input("Limit", 1, 1000, 100)
    submitted = st.form_submit_button("Search")
    if submitted:
        filters = {}
        if name: filters["customer_name"] = name
        if active != "Any": filters["is_active"] = int(active)
        rows = crud.list(limit=limit, filters=filters)
        st.session_state["cust_rows"] = to_df(rows)

df = st.session_state.get("cust_rows")
if isinstance(df, pd.DataFrame) and not df.empty:
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Use Search to display customers.")

st.divider()
st.subheader("Create / Update / Delete")
with st.form("cust_cud", clear_on_submit=True):
    mode = st.selectbox("Action", ["Create", "Update", "Delete"])
    customer_id = st.number_input("Customer ID (for Update/Delete)", min_value=0, step=1, value=0)
    customer_name = st.text_input("Name")
    email = st.text_input("Email")
    phone = st.text_input("Phone")
    is_active = st.selectbox("Active?", [1,0], 0)
    submitted = st.form_submit_button("Apply")
    if submitted:
        try:
            if mode == "Create":
                obj = crud.create({
                    "customer_name": customer_name,
                    "email": email or None,
                    "phone": phone or None,
                    "is_active": int(is_active)
                })
                notify_success(f"Created customer_id={getattr(obj, 'customer_id', None)}")
            elif mode == "Update":
                data = {}
                if customer_name: data["customer_name"] = customer_name
                if email: data["email"] = email
                if phone: data["phone"] = phone
                data["is_active"] = int(is_active)
                crud.update("customer_id", customer_id, data)
                notify_success(f"Updated customer_id={customer_id}")
            else:
                crud.delete("customer_id", customer_id)
                notify_success(f"Deleted customer_id={customer_id}")
        except Exception as e:
            notify_error(str(e))
