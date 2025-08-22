import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

# Feature flag: PRO vs Demo
ENABLE_PRO = os.getenv("ENABLE_PRO", "false").lower() in ("1", "true")
try:
    if ENABLE_PRO:
        from monitoring_core import ProFeatures  # private package (not included in demo)
    else:
        ProFeatures = None
except Exception:
    ProFeatures = None

# Initialize session state for alerts if not exists
if 'alerts' not in st.session_state:
    st.session_state.alerts = []

# Set page configuration
st.set_page_config(
    page_title="Data Pipeline Monitor (Demo)",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title and description
st.title("📊 Data Pipeline Monitor — Demo")
if not ENABLE_PRO:
    st.info("Demo build — Commercial use requires a paid license. PRO features are disabled.")

st.markdown("""
This is a lightweight, mock-only demo of the Data Pipeline Monitor. It generates synthetic
pipeline runs locally to showcase the dashboard UX without any cloud dependencies.
""")

# Sidebar configuration
st.sidebar.header("Dashboard Controls")

# Alert configuration
st.sidebar.subheader("Alert Configuration")
alert_thresholds = {
    'success_rate': st.sidebar.slider("Success Rate Threshold (%)", 0, 100, 95),
    'duration': st.sidebar.number_input("Max Duration Threshold (ms)", min_value=100, value=1000),
    'memory_usage': st.sidebar.number_input("Max Memory Usage (MB)", min_value=100, value=800),
    'cpu_usage': st.sidebar.slider("CPU Usage Threshold (%)", 0, 100, 80),
}

# Data source selector (Mock-only)
data_source = st.sidebar.radio("Select Data Source", ["Mock Data"], help="Demo mode uses mock data only")

# Date range selector
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(datetime.now() - timedelta(days=7), datetime.now()),
    max_value=datetime.now()
)

# Refresh rate selector
refresh_rate = st.sidebar.selectbox(
    "Dashboard Refresh Rate",
    ["1 minute", "5 minutes", "15 minutes", "30 minutes", "1 hour"],
)

def generate_mock_pipeline_data():
    pipelines = ['ETL_Customer_Data', 'Load_Sales_Data', 'Update_Inventory', 'Generate_Reports']
    data = []

    start_date = date_range[0]
    end_date = date_range[1]
    current_date = start_date

    while current_date <= end_date:
        for pipeline in pipelines:
            for _ in range(random.randint(1, 4)):
                timestamp = pd.Timestamp(current_date) + timedelta(
                    hours=random.randint(0, 23), minutes=random.randint(0, 59)
                )
                status = 'Success' if random.random() > 0.1 else 'Failed'
                duration = random.randint(100, 1000)
                data.append({
                    'pipeline_name': pipeline,
                    'status': status,
                    'start_time': timestamp,
                    'duration_in_ms': duration,
                    'records_processed': random.randint(1000, 10000),
                    'memory_usage_mb': random.randint(100, 1000),
                    'cpu_usage_percent': random.randint(10, 90)
                })
        current_date += timedelta(days=1)

    return pd.DataFrame(data)

def check_alerts(pipeline_data, thresholds):
    alerts = []
    success_rate = (pipeline_data['status'] == 'Success').mean() * 100
    if success_rate < thresholds['success_rate']:
        alerts.append({'level': 'ERROR', 'title': 'Low Pipeline Success Rate',
                       'message': f"Current success rate ({success_rate:.1f}%) is below threshold ({thresholds['success_rate']}%)"})

    long_running = pipeline_data[pipeline_data['duration_in_ms'] > thresholds['duration']]
    if not long_running.empty:
        alerts.append({'level': 'WARNING', 'title': 'Long Running Pipelines Detected',
                       'message': f"{len(long_running)} pipeline(s) exceeded duration threshold of {thresholds['duration']}ms"})

    high_memory = pipeline_data[pipeline_data['memory_usage_mb'] > thresholds['memory_usage']]
    if not high_memory.empty:
        alerts.append({'level': 'WARNING', 'title': 'High Memory Usage Detected',
                       'message': f"{len(high_memory)} pipeline(s) exceeded memory threshold of {thresholds['memory_usage']}MB"})

    high_cpu = pipeline_data[pipeline_data['cpu_usage_percent'] > thresholds['cpu_usage']]
    if not high_cpu.empty:
        alerts.append({'level': 'WARNING', 'title': 'High CPU Usage Detected',
                       'message': f"{len(high_cpu)} pipeline(s) exceeded CPU threshold of {thresholds['cpu_usage']}%"})

    return alerts

# Load mock data (demo)
pipeline_data = generate_mock_pipeline_data()

# Alerts
current_alerts = check_alerts(pipeline_data, alert_thresholds)
if current_alerts:
    st.session_state.alerts.extend(current_alerts)

if st.session_state.alerts:
    with st.expander("🚨 Active Alerts", expanded=True):
        for alert in st.session_state.alerts:
            alert_color = "red" if alert['level'] == "ERROR" else "orange"
            st.markdown(
                f"""
                <div style='padding: 10px; border-left: 5px solid {alert_color}; background-color: {alert_color}22;'>
                <h4 style='color: {alert_color}; margin: 0;'>{alert['title']}</h4>
                <p style='margin: 5px 0;'>{alert['message']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if st.button("Clear Alerts"):
            st.session_state.alerts = []
            st.rerun()

# KPIs
st.header("📈 Key Performance Indicators")
success_rate = (pipeline_data['status'] == 'Success').mean() * 100
avg_duration = pipeline_data['duration_in_ms'].mean() / 1000
failed_runs = len(pipeline_data[pipeline_data['status'] == 'Failed'])
records_total = pipeline_data['records_processed'].sum()

cols = st.columns(4)
cols[0].metric("Success Rate", f"{success_rate:.1f}%")
cols[1].metric("Avg Duration", f"{avg_duration:.1f}s")
cols[2].metric("Failed Runs", f"{failed_runs}")
cols[3].metric("Records Processed", f"{records_total:,}")

# Charts
st.header("📊 Pipeline Analytics")
status_counts = pipeline_data['status'].value_counts()
st.plotly_chart(px.pie(values=status_counts.values, names=status_counts.index, title="Pipeline Status"))

fig_duration = px.box(pipeline_data, x='pipeline_name', y='duration_in_ms', color='status', title="Duration by Pipeline")
st.plotly_chart(fig_duration)

# Footer
st.markdown("---")
st.caption("Demo build — Commercial use requires a paid license. © 2025 Data Pipeline Monitor Demo")
