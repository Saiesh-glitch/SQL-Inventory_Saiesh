\
import pandas as pd
import streamlit as st

def to_df(objects):
    if not objects:
        return pd.DataFrame()
    # Handle SQLAlchemy ORM objects
    rows = []
    for o in objects:
        # Use SQLAlchemy-inspection for attributes
        data = {}
        for k in dir(o):
            if k.startswith("_"):
                continue
            try:
                v = getattr(o, k)
                # avoid methods/relationships by filtering simple types
                if isinstance(v, (int, float, str, bool, type(None))):
                    data[k] = v
            except Exception:
                pass
        rows.append(data)
    return pd.DataFrame(rows)

def notify_success(msg: str):
    st.success(msg, icon="✅")

def notify_error(msg: str):
    st.error(msg, icon="❌")

def notify_info(msg: str):
    st.info(msg, icon="ℹ️")
