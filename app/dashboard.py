import streamlit as st
import pandas as pd
import httpx
from sqlalchemy import create_engine
import os

# Streamlit config
st.set_page_config(page_title="Guardian Command Center", page_icon="🛡️", layout="wide")

# Database connection using synchronous psycopg2 for Pandas
DATABASE_URL = os.getenv("DATABASE_URL_SYNC", "postgresql://guardian_user:guardian_password@localhost:5432/guardian_db")
engine = create_engine(DATABASE_URL)

st.title("🛡️ Guardian Command Center")
st.subheader("Zero-Trust Security Gateway for Agentic Applications")

# Load data
@st.cache_data(ttl=5)
def load_data():
    try:
        query = "SELECT * FROM audit_logs ORDER BY timestamp DESC"
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        return pd.DataFrame()

df = load_data()

# Check system health
@st.cache_data(ttl=5)
def check_health():
    try:
        res = httpx.get("http://localhost:8000/health", timeout=2)
        return res.status_code == 200
    except:
        return False

is_live = check_health()

# Metrics (Top Row)
col1, col2, col3 = st.columns(3)

if not df.empty:
    total_interceptions = len(df[df['status'].isin(['BLOCKED', 'PAUSED'])])
    total_savings = df[df['status'] == 'BLOCKED']['amount'].sum()
else:
    total_interceptions = 0
    total_savings = 0.0

with col1:
    st.metric("Total Interceptions (ASI-02)", total_interceptions)
with col2:
    st.metric("Total Savings (€) (Blocked)", f"€ {total_savings:.2f}")
with col3:
    status_text = "🟢 LIVE" if is_live else "🔴 OFFLINE"
    st.metric("System Status", status_text)

st.markdown("---")

# Interception frequency over time
st.subheader("Interception Frequency")
if not df.empty:
    # Group by minute
    df['minute'] = pd.to_datetime(df['timestamp']).dt.floor('Min')
    freq_df = df.groupby('minute').size().reset_index(name='count')
    freq_df.set_index('minute', inplace=True)
    st.line_chart(freq_df)
else:
    st.info("No data available yet.")

# The Audit Feed
st.subheader("The Audit Feed")
if not df.empty:
    display_df = df[['timestamp', 'agent_id', 'tool', 'amount', 'order_id', 'status', 'id']]
    st.dataframe(display_df, use_container_width=True)
else:
    st.info("No audit logs found.")
