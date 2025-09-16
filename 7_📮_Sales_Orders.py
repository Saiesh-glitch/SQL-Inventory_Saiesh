\
import streamlit as st
import pandas as pd
from sqlalchemy import text
from db import get_engine, get_session, get_reflected_base
from crud import CRUD
from utils import to_df, notify_success, notify_error

st.header("📮 Sales Orders")

engine = get_engine()
Base = get_reflected_base(engine)
sess = get_session(engine)

SO = Base.classes.sales_orders
SOI = Base.classes.sales_order_items

crud_so = CRUD(sess, SO)
crud_soi = CRUD(sess, SOI)

st.subheader("Create SO (Header)")
with st.form("so_header", clear_on_submit=True):
    customer_id = st.number_input("Customer ID*", min_value=1, step=1)
    warehouse_id = st.number_input("Warehouse ID*", min_value=1, step=1)
    created_by = st.number_input("Created By (user_id)*", min_value=1, step=1)
    submitted = st.form_submit_button("Create SO")
    if submitted:
        try:
            so = crud_so.create({
                "customer_id": int(customer_id),
                "warehouse_id": int(warehouse_id),
                "created_by": int(created_by),
                "status": "CONFIRMED"
            })
            notify_success(f"SO created: so_id={getattr(so, 'so_id', None)}")
        except Exception as e:
            notify_error(str(e))

st.subheader("Add SO Item")
with st.form("so_item", clear_on_submit=True):
    so_id = st.number_input("SO ID*", min_value=1, step=1)
    product_id = st.number_input("Product ID*", min_value=1, step=1)
    ordered_qty = st.number_input("Ordered Qty*", min_value=0.01, step=1.0, format="%.2f")
    unit_price = st.number_input("Unit Price*", min_value=0.0, step=0.01, format="%.2f")
    submitted = st.form_submit_button("Add Item")
    if submitted:
        try:
            soi = crud_soi.create({
                "so_id": int(so_id),
                "product_id": int(product_id),
                "ordered_qty": float(ordered_qty),
                "unit_price": float(unit_price)
            })
            notify_success(f"SO Item added: so_item_id={getattr(soi, 'so_item_id', None)}")
        except Exception as e:
            notify_error(str(e))

st.divider()
st.subheader("Browse SOs")
with engine.connect() as conn:
    try:
        df = pd.read_sql("""
            SELECT s.so_id, s.status, s.created_at, c.customer_name, w.warehouse_code
            FROM sales_orders s
            JOIN customers c ON c.customer_id=s.customer_id
            JOIN warehouses w ON w.warehouse_id=s.warehouse_id
            ORDER BY s.so_id DESC LIMIT 200
        """, conn)
        st.dataframe(df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.info(f"No SOs yet. ({e})")
