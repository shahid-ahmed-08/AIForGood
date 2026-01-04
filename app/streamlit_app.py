import streamlit as st
import snowflake.connector
import pandas as pd
import os
from datetime import datetime

# ==========================================
# CONFIGURATION & SETUP
# ==========================================
st.set_page_config(
    page_title="Privacy-Safe Insights",
    page_icon="🔒",
    layout="wide"
)

# Map Questions to Views and Explanations
QUERY_OPTIONS = {
    "1. Do regions with higher subsidies have lower default rates?": {
        "view": "CLEANROOM_SCHEMA.VIEW_Q1_DEFAULT_VS_SUBSIDY",
        "explanation": "This analysis correlates aggregated loan defaults with subsidy buckets (Low/Medium/High) across regions. Data is filtered to ensure minimum cohort sizes of 50."
    },
    "2. Which age groups show the highest default risk?": {
        "view": "CLEANROOM_SCHEMA.VIEW_Q2_HIGH_RISK_AGE_GROUPS",
        "explanation": "Identifies high-risk age demographics by calculating default rates on aggregated totals. Individual loan details are strictly hidden."
    },
    "3. Comparison of metrics: Rural vs Urban": {
        "view": "CLEANROOM_SCHEMA.VIEW_Q3_RURAL_VS_URBAN",
        "explanation": "A side-by-side comparison of loan volume, defaults, and subsidy density split by Urban and Rural regions."
    },
    "4. How are risk trends evolving over time?": {
        "view": "CLEANROOM_SCHEMA.VIEW_Q4_PRE_POST_TREND",
        "explanation": "Time-series view of daily loan and subsidy activity. Gaps in dates may occur if daily volumes drop below the privacy threshold (50)."
    },
    "5. Which specific segments require review?": {
        "view": "CLEANROOM_SCHEMA.VIEW_Q5_SEGMENTS_TO_REVIEW",
        "explanation": "Highlights the intersection of Age, Region, and Subsidy Bucket where default rates exceed 10%. Useful for targeted policy adjustment."
    }
}

# ==========================================
# SNOWFLAKE CONNECTION
# ==========================================
@st.cache_resource
def init_connection():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema="CLEANROOM_SCHEMA"
    )

def run_query(conn, query):
    with conn.cursor() as cur:
        cur.execute(query)
        return cur.fetch_pandas_all()

def log_audit(conn, view_name, status, reason):
    # Logs the execution to the audit table
    # Assumes table: CLEANROOM_SCHEMA.AUDIT_LOGS(VIEW_NAME, STATUS, REASON, QUERY_TIMESTAMP)
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sql = f"""
            INSERT INTO CLEANROOM_SCHEMA.AUDIT_LOGS (VIEW_NAME, STATUS, REASON, QUERY_TIMESTAMP)
            VALUES ('{view_name}', '{status}', '{reason}', '{timestamp}')
        """
        with conn.cursor() as cur:
            cur.execute(sql)
    except Exception as e:
        st.error(f"Audit Log Failed: {e}")

# ==========================================
# MAIN APP UI
# ==========================================

# 1. Title
st.title("🔒 Privacy-Safe Cross-Company Insights")
st.markdown("### Regulator-Grade Data Clean Room Prototype")
st.markdown("Execute pre-approved, privacy-preserving queries against combined Bank and Government data.")
st.divider()

# 2. Dropdown
conn = init_connection()
selected_question = st.selectbox("Select Analysis Question:", list(QUERY_OPTIONS.keys()))

selected_view = QUERY_OPTIONS[selected_question]["view"]
selected_explanation = QUERY_OPTIONS[selected_question]["explanation"]

# 3. Operations
col1, col2 = st.columns([2, 1])

with col1:
    if st.button("Run Analysis", type="primary"):
        with st.spinner("Executing Secure View..."):
            try:
                # A. Log the attempt
                log_audit(conn, selected_view, "ALLOWED", "Pre-approved query executed")
                
                # B. Run the query
                # Note: We select * from the VIEW, not the table. The View handles privacy.
                df = run_query(conn, f"SELECT * FROM {selected_view}")
                
                # 4. Results
                st.success("Query Completed Successfully")
                st.dataframe(df, use_container_width=True)
                
                # 5. Explanation
                st.info(f"ℹ️ **Explanation:** {selected_explanation}")
                
            except Exception as e:
                st.error(f"Error executing query: {e}")
                log_audit(conn, selected_view, "ERROR", str(e).replace("'", ""))

with col2:
    # 6. Audit Log Preview
    st.subheader("📋 Audit Log Trail")
    try:
        audit_df = run_query(conn, "SELECT * FROM CLEANROOM_SCHEMA.AUDIT_LOGS ORDER BY QUERY_TIMESTAMP DESC LIMIT 5")
        st.dataframe(audit_df, hide_index=True)
    except Exception:
        st.warning("Audit logs not available yet.")

st.divider()
st.caption("System Status: 🟢 Secure Connection Established | 🛡️ Privacy Rules Enforced")
