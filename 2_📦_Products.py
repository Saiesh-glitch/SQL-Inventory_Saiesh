\
import streamlit as st
import pandas as pd
from db import get_engine, get_session, get_reflected_base
from crud import CRUD
from utils import to_df, notify_success, notify_error

st.header("📦 Products")

engine = get_engine()
Base = get_reflected_base(engine)
sess = get_session(engine)

Product = Base.classes.products
Category = Base.classes.categories
Unit = Base.classes.units

crud_prod = CRUD(sess, Product)

# List products
st.subheader("List / Search")
with st.form("search_form", clear_on_submit=False):
    sku = st.text_input("SKU (supports % wildcard)", value="")
    name = st.text_input("Product Name (supports % wildcard)", value="")
    is_active = st.selectbox("Active?", options=["Any", "1", "0"], index=0)
    limit = st.number_input("Limit", 1, 1000, 100)
    submitted = st.form_submit_button("Search")
    if submitted:
        filters = {}
        if sku: filters["sku"] = sku
        if name: filters["product_name"] = name
        if is_active != "Any": filters["is_active"] = int(is_active)
        rows = crud_prod.list(limit=limit, filters=filters)
        st.session_state["product_rows"] = to_df(rows)

df = st.session_state.get("product_rows")
if isinstance(df, pd.DataFrame) and not df.empty:
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Use Search to display products.")

st.divider()
st.subheader("Create New Product")

with st.form("create_product", clear_on_submit=True):
    sku = st.text_input("SKU*", placeholder="UNIQ-001")
    product_name = st.text_input("Name*", placeholder="Sample Item")
    category_id = st.number_input("Category ID", min_value=0, value=0)
    unit_code = st.text_input("Unit Code*", placeholder="EA")
    reorder_point = st.number_input("Reorder Point", min_value=0.0, step=1.0, value=0.0)
    safety_stock = st.number_input("Safety Stock", min_value=0.0, step=1.0, value=0.0)
    standard_cost = st.number_input("Standard Cost", min_value=0.0, step=0.01, value=0.0)
    list_price = st.number_input("List Price", min_value=0.0, step=0.01, value=0.0)
    is_active = st.checkbox("Active", value=True)

    submitted = st.form_submit_button("Create Product")
    if submitted:
        try:
            obj = crud_prod.create({
                "sku": sku,
                "product_name": product_name,
                "category_id": int(category_id) if category_id else None,
                "unit_code": unit_code,
                "reorder_point": reorder_point,
                "safety_stock": safety_stock,
                "standard_cost": standard_cost,
                "list_price": list_price,
                "is_active": 1 if is_active else 0
            })
            notify_success(f"Created product_id={getattr(obj, 'product_id', None)}")
        except Exception as e:
            notify_error(str(e))

st.divider()
st.subheader("Update / Delete")

with st.form("update_delete", clear_on_submit=True):
    product_id = st.number_input("Product ID*", min_value=1, step=1)
    mode = st.selectbox("Action", options=["Update", "Delete"], index=0)

    if mode == "Update":
        product_name = st.text_input("Name")
        list_price = st.number_input("List Price", min_value=0.0, step=0.01, value=0.0)
        is_active = st.selectbox("Active?", options=[1,0], index=0)
        submitted = st.form_submit_button("Apply")
        if submitted:
            try:
                data = {}
                if product_name: data["product_name"] = product_name
                data["list_price"] = list_price
                data["is_active"] = int(is_active)
                obj = crud_prod.update("product_id", product_id, data)
                notify_success(f"Updated product_id={product_id}")
            except Exception as e:
                notify_error(str(e))
    else:
        submitted = st.form_submit_button("Delete")
        if submitted:
            try:
                crud_prod.delete("product_id", product_id)
                notify_success(f"Deleted product_id={product_id}")
            except Exception as e:
                notify_error(str(e))
