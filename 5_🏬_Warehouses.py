\
import streamlit as st
import pandas as pd
from db import get_engine, get_session, get_reflected_base
from crud import CRUD
from utils import to_df, notify_success, notify_error

st.header("🏬 Warehouses")

engine = get_engine()
Base = get_reflected_base(engine)
sess = get_session(engine)

Warehouse = Base.classes.warehouses
crud = CRUD(sess, Warehouse)

st.subheader("List / Search")
with st.form("search_wh", clear_on_submit=False):
    code = st.text_input("Warehouse Code (supports %)", "")
    limit = st.number_input("Limit", 1, 1000, 100)
    submitted = st.form_submit_button("Search")
    if submitted:
        filters = {}
        if code: filters["warehouse_code"] = code
        rows = crud.list(limit=limit, filters=filters)
        st.session_state["wh_rows"] = to_df(rows)

df = st.session_state.get("wh_rows")
if isinstance(df, pd.DataFrame) and not df.empty:
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Use Search to display warehouses.")

st.divider()
st.subheader("Create / Update / Delete")
with st.form("wh_cud", clear_on_submit=True):
    mode = st.selectbox("Action", ["Create", "Update", "Delete"])
    warehouse_id = st.number_input("Warehouse ID (for Update/Delete)", min_value=0, step=1, value=0)
    warehouse_code = st.text_input("Code")
    warehouse_name = st.text_input("Name")
    submitted = st.form_submit_button("Apply")
    if submitted:
        try:
            if mode == "Create":
                obj = crud.create({
                    "warehouse_code": warehouse_code,
                    "warehouse_name": warehouse_name
                })
                notify_success(f"Created warehouse_id={getattr(obj, 'warehouse_id', None)}")
            elif mode == "Update":
                data = {}
                if warehouse_code: data["warehouse_code"] = warehouse_code
                if warehouse_name: data["warehouse_name"] = warehouse_name
                crud.update("warehouse_id", warehouse_id, data)
                notify_success(f"Updated warehouse_id={warehouse_id}")
            else:
                crud.delete("warehouse_id", warehouse_id)
                notify_success(f"Deleted warehouse_id={warehouse_id}")
        except Exception as e:
            notify_error(str(e))
