\
import streamlit as st
import pandas as pd
import plotly.express as px
from db import get_engine

st.header("📊 Inventory Insights")

engine = get_engine()

with engine.connect() as conn:
    try:
        df = pd.read_sql("""
            SELECT sl.product_id, p.sku, p.product_name, sl.warehouse_id, w.warehouse_code,
                   sl.on_hand, sl.allocated, sl.avg_cost,
                   (sl.on_hand * sl.avg_cost) AS inventory_value
            FROM stock_levels sl
            JOIN products p ON p.product_id = sl.product_id
            JOIN warehouses w ON w.warehouse_id = sl.warehouse_id
            ORDER BY inventory_value DESC
            LIMIT 500
        """, conn)
        st.dataframe(df, use_container_width=True, hide_index=True)
        if not df.empty:
            fig = px.bar(df, x="sku", y="inventory_value", hover_data=["product_name", "warehouse_code"])
            st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.info(f"Add stock records to view insights. ({e})")
