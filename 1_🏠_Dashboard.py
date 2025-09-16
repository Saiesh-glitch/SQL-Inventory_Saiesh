\
import streamlit as st
import pandas as pd
from db import get_engine, get_session, get_reflected_base
from sqlalchemy import text

st.header("🏠 Dashboard")

engine = get_engine()
Base = get_reflected_base(engine)
sess = get_session(engine)

# Show high-level counts
counts = {}
for name in ["products", "suppliers", "customers", "warehouses", "purchase_orders", "sales_orders", "inventory_movements", "stock_levels"]:
    try:
        result = sess.execute(text(f"SELECT COUNT(*) AS c FROM {name}"))
        counts[name] = result.scalar_one()
    except Exception:
        counts[name] = "N/A"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Products", counts.get("products"))
c2.metric("Suppliers", counts.get("suppliers"))
c3.metric("Customers", counts.get("customers"))
c4.metric("Warehouses", counts.get("warehouses"))

c5, c6, c7, c8 = st.columns(4)
c5.metric("POs", counts.get("purchase_orders"))
c6.metric("SOs", counts.get("sales_orders"))
c7.metric("Movements", counts.get("inventory_movements"))
c8.metric("Stock Records", counts.get("stock_levels"))

st.divider()
st.subheader("Quick Peek")
with engine.connect() as conn:
    try:
        df = pd.read_sql("SELECT product_id, sku, product_name, list_price, is_active, created_at FROM products ORDER BY product_id DESC LIMIT 25", conn)
        st.dataframe(df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.info(f"Add some products to see them here. ({e})")
