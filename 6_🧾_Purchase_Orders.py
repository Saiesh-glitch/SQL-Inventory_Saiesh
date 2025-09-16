\
import streamlit as st
import pandas as pd
from sqlalchemy import text
from db import get_engine, get_session, get_reflected_base
from crud import CRUD
from utils import to_df, notify_success, notify_error

st.header("🧾 Purchase Orders")

engine = get_engine()
Base = get_reflected_base(engine)
sess = get_session(engine)

PO = Base.classes.purchase_orders
POI = Base.classes.purchase_order_items

crud_po = CRUD(sess, PO)
crud_poi = CRUD(sess, POI)

st.subheader("Create PO (Header)")
with st.form("po_header", clear_on_submit=True):
    supplier_id = st.number_input("Supplier ID*", min_value=1, step=1)
    warehouse_id = st.number_input("Warehouse ID*", min_value=1, step=1)
    created_by = st.number_input("Created By (user_id)*", min_value=1, step=1)
    submitted = st.form_submit_button("Create PO")
    if submitted:
        try:
            po = crud_po.create({
                "supplier_id": int(supplier_id),
                "warehouse_id": int(warehouse_id),
                "created_by": int(created_by),
                "status": "PLACED"
            })
            notify_success(f"PO created: po_id={getattr(po, 'po_id', None)}")
        except Exception as e:
            notify_error(str(e))

st.subheader("Add PO Item")
with st.form("po_item", clear_on_submit=True):
    po_id = st.number_input("PO ID*", min_value=1, step=1)
    product_id = st.number_input("Product ID*", min_value=1, step=1)
    ordered_qty = st.number_input("Ordered Qty*", min_value=0.01, step=1.0, format="%.2f")
    unit_cost = st.number_input("Unit Cost*", min_value=0.0, step=0.01, format="%.4f")
    submitted = st.form_submit_button("Add Item")
    if submitted:
        try:
            poi = crud_poi.create({
                "po_id": int(po_id),
                "product_id": int(product_id),
                "ordered_qty": float(ordered_qty),
                "unit_cost": float(unit_cost)
            })
            notify_success(f"PO Item added: po_item_id={getattr(poi, 'po_item_id', None)}")
        except Exception as e:
            notify_error(str(e))

st.divider()
st.subheader("Browse POs")
with engine.connect() as conn:
    try:
        df = pd.read_sql("""
            SELECT p.po_id, p.status, p.created_at, s.supplier_name, w.warehouse_code
            FROM purchase_orders p
            JOIN suppliers s ON s.supplier_id=p.supplier_id
            JOIN warehouses w ON w.warehouse_id=p.warehouse_id
            ORDER BY p.po_id DESC LIMIT 200
        """, conn)
        st.dataframe(df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.info(f"No POs yet. ({e})")
