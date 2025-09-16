\
import streamlit as st
from dotenv import load_dotenv
from db import get_engine, get_session, get_reflected_base
import psutil

load_dotenv()

st.set_page_config(page_title="IMS Admin", page_icon="📦", layout="wide")

st.sidebar.title("IMS Admin")
st.sidebar.caption("Streamlit + MySQL (SQLAlchemy reflection)")

with st.sidebar.expander("Runtime Info", expanded=False):
    st.write("CPU:", psutil.cpu_percent(interval=0.1), "%")
    mem = psutil.virtual_memory()
    st.write(f"RAM used: {mem.percent}%")

st.title("📦 Inventory Management System (IMS) — Admin Panel")

st.markdown(
    """
    **Welcome!** Use the pages on the left to manage master data and transactions:
    - Products, Suppliers, Customers, Warehouses
    - Purchase Orders, Sales Orders
    - Inventory Insights (stock levels, valuation)
    """
)

try:
    engine = get_engine()
    Base = get_reflected_base(engine)
    st.success("✅ Connected to MySQL")
except Exception as e:
    st.error(f"❌ Connection failed: {e}")
    st.stop()

with st.expander("Reflected Tables", expanded=False):
    st.write(sorted(Base.classes.keys()))
