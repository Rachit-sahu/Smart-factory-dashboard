import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import numpy as np

# Import custom modules
from modules.data_generator import SmartFactoryDataGenerator
from modules.oee_calculator import OEECalculator
from modules.dashboard_components import DashboardComponents
from modules.alerts import AlertSystem

# Page configuration
st.set_page_config(
    page_title="Smart Factory Dashboard",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'data_generator' not in st.session_state:
    st.session_state.data_generator = SmartFactoryDataGenerator()
if 'oee_calculator' not in st.session_state:
    st.session_state.oee_calculator = OEECalculator()
if 'dashboard_components' not in st.session_state:
    st.session_state.dashboard_components = DashboardComponents()
if 'alert_system' not in st.session_state:
    st.session_state.alert_system = AlertSystem()

def main():
    st.title("🏭 Smart Factory Monitoring Dashboard")
    st.markdown("Real-time production efficiency and IoT device monitoring")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Auto-refresh toggle
        auto_refresh = st.checkbox("Auto-refresh (30s)", value=True)
        
        # Production line selection
        production_lines = ["Line A", "Line B", "Line C", "Line D"]
        selected_lines = st.multiselect(
            "Select Production Lines",
            production_lines,
            default=production_lines
        )
        
        # Time range selection
        time_range = st.selectbox(
            "Time Range",
            ["Last Hour", "Last 4 Hours", "Last 8 Hours", "Last 24 Hours"],
            index=1
        )
        
        # Performance thresholds
        st.subheader("Performance Thresholds")
        oee_threshold = st.slider("OEE Threshold (%)", 0, 100, 85)
        availability_threshold = st.slider("Availability Threshold (%)", 0, 100, 90)
        quality_threshold = st.slider("Quality Threshold (%)", 0, 100, 95)
        
        # Manual refresh button
        if st.button("🔄 Refresh Data"):
            st.session_state.data_generator.generate_new_data()
            st.rerun()
    
    # Generate current data
    current_data = st.session_state.data_generator.get_current_data(selected_lines)
    historical_data = st.session_state.data_generator.get_historical_data(time_range, selected_lines)
    iot_data = st.session_state.data_generator.get_iot_device_data()
    
    # Calculate OEE metrics
    oee_metrics = st.session_state.oee_calculator.calculate_oee_metrics(current_data)
    
    # Check for alerts
    alerts = st.session_state.alert_system.check_alerts(current_data, iot_data, {
        'oee': oee_threshold,
        'availability': availability_threshold,
        'quality': quality_threshold
    })
    
    # Display alerts
    if alerts:
        st.error("⚠️ Active Alerts")
        for alert in alerts:
            st.warning(f"**{alert['severity']}**: {alert['message']} - {alert['timestamp']}")
    
    # Main dashboard layout
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.session_state.dashboard_components.display_metric_card(
            "Overall OEE",
            f"{oee_metrics['overall_oee']:.1f}%",
            oee_metrics['oee_trend'],
            "📊"
        )
    
    with col2:
        st.session_state.dashboard_components.display_metric_card(
            "Availability",
            f"{oee_metrics['availability']:.1f}%",
            oee_metrics['availability_trend'],
            "🟢"
        )
    
    with col3:
        st.session_state.dashboard_components.display_metric_card(
            "Performance",
            f"{oee_metrics['performance']:.1f}%",
            oee_metrics['performance_trend'],
            "⚡"
        )
    
    with col4:
        st.session_state.dashboard_components.display_metric_card(
            "Quality",
            f"{oee_metrics['quality']:.1f}%",
            oee_metrics['quality_trend'],
            "✅"
        )
    
    # Production line status
    st.header("📈 Production Line Status")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Production line overview
        line_status_fig = st.session_state.dashboard_components.create_production_line_chart(current_data)
        st.plotly_chart(line_status_fig, use_container_width=True)
    
    with col2:
        # OEE comparison chart
        oee_comparison_fig = st.session_state.dashboard_components.create_oee_comparison_chart(current_data)
        st.plotly_chart(oee_comparison_fig, use_container_width=True)
    
    # Historical trends
    st.header("📊 Historical Trends")
    
    # Time series charts
    trends_fig = st.session_state.dashboard_components.create_historical_trends_chart(historical_data)
    st.plotly_chart(trends_fig, use_container_width=True)
    
    # IoT Device Monitoring
    st.header("🔗 IoT Device Monitoring")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Device status overview
        device_status_fig = st.session_state.dashboard_components.create_device_status_chart(iot_data)
        st.plotly_chart(device_status_fig, use_container_width=True)
    
    with col2:
        # Device health metrics
        device_health_fig = st.session_state.dashboard_components.create_device_health_chart(iot_data)
        st.plotly_chart(device_health_fig, use_container_width=True)
    
    # Detailed data tables
    st.header("📋 Detailed Analytics")
    
    tab1, tab2, tab3 = st.tabs(["Production Data", "IoT Devices", "Downtime Analysis"])
    
    with tab1:
        st.subheader("Current Production Metrics")
        production_df = pd.DataFrame(current_data)
        st.dataframe(production_df, use_container_width=True)
        
        # Export functionality
        csv = production_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Production Data",
            data=csv,
            file_name=f"production_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with tab2:
        st.subheader("IoT Device Status")
        iot_df = pd.DataFrame(iot_data)
        st.dataframe(iot_df, use_container_width=True)
        
        # Export functionality
        csv = iot_df.to_csv(index=False)
        st.download_button(
            label="📥 Download IoT Data",
            data=csv,
            file_name=f"iot_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with tab3:
        st.subheader("Downtime Analysis")
        downtime_analysis = st.session_state.oee_calculator.analyze_downtime(historical_data)
        
        if downtime_analysis:
            downtime_df = pd.DataFrame(downtime_analysis)
            st.dataframe(downtime_df, use_container_width=True)
            
            # Downtime reasons chart
            downtime_fig = st.session_state.dashboard_components.create_downtime_analysis_chart(downtime_analysis)
            st.plotly_chart(downtime_fig, use_container_width=True)
        else:
            st.info("No significant downtime events in the selected time range.")
    
    # Auto-refresh functionality
    if auto_refresh:
        time.sleep(30)
        st.rerun()

if __name__ == "__main__":
    main()
