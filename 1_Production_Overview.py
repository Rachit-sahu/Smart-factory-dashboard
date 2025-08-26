import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Production Overview",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Production Overview")

# Get data from session state
data_manager = st.session_state.get('data_manager')
oee_calculator = st.session_state.get('oee_calculator')

if not data_manager or not oee_calculator:
    st.error("Data manager not initialized. Please return to the main dashboard.")
    st.stop()

# Time range selector
col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    time_range = st.selectbox(
        "Select Time Range",
        options=['Last Hour', 'Last 4 Hours', 'Last 8 Hours', 'Last 24 Hours', 'Last Week'],
        index=3
    )

with col2:
    refresh_rate = st.selectbox(
        "Auto Refresh",
        options=['Off', '30 seconds', '1 minute', '5 minutes'],
        index=2
    )

with col3:
    if st.button("🔄 Refresh"):
        st.rerun()

# Convert time range to hours
time_mapping = {
    'Last Hour': 1,
    'Last 4 Hours': 4,
    'Last 8 Hours': 8,
    'Last 24 Hours': 24,
    'Last Week': 168
}
hours = time_mapping[time_range]

# Get production data
production_data = data_manager.get_current_production_data()

if production_data.empty:
    st.warning("⚠️ No production data available for the selected time range.")
    st.info("Please check your data connections in the Configuration page.")
    st.stop()

# Current status metrics
st.header("Current Production Status")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    current_oee = oee_calculator.calculate_current_oee(production_data)
    st.metric(
        label="Current OEE",
        value=f"{current_oee:.1f}%",
        delta=f"{current_oee - 75:.1f}%"
    )

with col2:
    availability = oee_calculator.calculate_availability(production_data)
    st.metric(
        label="Availability",
        value=f"{availability:.1f}%",
        delta=f"{availability - 85:.1f}%"
    )

with col3:
    performance = oee_calculator.calculate_performance(production_data)
    st.metric(
        label="Performance",
        value=f"{performance:.1f}%",
        delta=f"{performance - 90:.1f}%"
    )

with col4:
    quality = oee_calculator.calculate_quality(production_data)
    st.metric(
        label="Quality",
        value=f"{quality:.1f}%",
        delta=f"{quality - 95:.1f}%"
    )

with col5:
    if not production_data.empty:
        latest = production_data.iloc[-1]
        production_rate = latest.get('production_rate', 0)
        target_rate = latest.get('target_rate', 100)
        st.metric(
            label="Production Rate",
            value=f"{production_rate:.0f} units/hr",
            delta=f"{production_rate - target_rate:.0f}"
        )

# Production trends
st.header("Production Trends")

# Get historical data
hourly_data = data_manager.get_hourly_production_data()

if not hourly_data.empty:
    col1, col2 = st.columns(2)
    
    with col1:
        # Production rate trend
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=hourly_data['timestamp'],
            y=hourly_data['production_rate'],
            mode='lines+markers',
            name='Actual Rate',
            line=dict(color='#1f77b4', width=2)
        ))
        
        if 'target_rate' in hourly_data.columns:
            fig.add_trace(go.Scatter(
                x=hourly_data['timestamp'],
                y=hourly_data['target_rate'],
                mode='lines',
                name='Target Rate',
                line=dict(color='red', width=2, dash='dash')
            ))
        
        fig.update_layout(
            title="Production Rate Trend",
            xaxis_title="Time",
            yaxis_title="Units per Hour",
            height=400,
            showlegend=True
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # OEE trend calculation
        historical_oee = oee_calculator.calculate_historical_oee(production_data, hours)
        
        if not historical_oee.empty:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=historical_oee['timestamp'],
                y=historical_oee['oee'],
                mode='lines+markers',
                name='OEE',
                line=dict(color='#2ca02c', width=2)
            ))
            
            # Add target line
            fig.add_hline(y=75, line_dash="dash", line_color="red", 
                         annotation_text="Target OEE (75%)")
            
            fig.update_layout(
                title="OEE Trend",
                xaxis_title="Time",
                yaxis_title="OEE (%)",
                height=400,
                yaxis=dict(range=[0, 100])
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Calculating OEE trends...")

# Detailed breakdown
st.header("Detailed Performance Breakdown")

oee_breakdown = oee_calculator.get_oee_breakdown(production_data)

if oee_breakdown:
    col1, col2 = st.columns(2)
    
    with col1:
        # OEE components chart
        components = ['Availability', 'Performance', 'Quality']
        values = [
            oee_breakdown['availability'],
            oee_breakdown['performance'],
            oee_breakdown['quality']
        ]
        
        fig = go.Figure(data=[
            go.Bar(
                x=components,
                y=values,
                marker_color=['#1f77b4', '#ff7f0e', '#2ca02c'],
                text=[f"{v:.1f}%" for v in values],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title="OEE Components",
            yaxis_title="Percentage (%)",
            height=400,
            yaxis=dict(range=[0, 100])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Loss breakdown
        losses = oee_breakdown.get('losses', {})
        
        if losses:
            loss_types = ['Availability Loss', 'Performance Loss', 'Quality Loss']
            loss_values = [
                losses.get('availability_loss', 0),
                losses.get('performance_loss', 0),
                losses.get('quality_loss', 0)
            ]
            
            fig = go.Figure(data=[
                go.Bar(
                    x=loss_types,
                    y=loss_values,
                    marker_color=['#d62728', '#ff7f0e', '#8c564b'],
                    text=[f"{v:.1f}%" for v in loss_values],
                    textposition='auto'
                )
            ])
            
            fig.update_layout(
                title="Production Losses",
                yaxis_title="Loss Percentage (%)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)

# Production metrics table
st.header("Current Production Metrics")

if oee_breakdown and 'metrics' in oee_breakdown:
    metrics = oee_breakdown['metrics']
    
    metrics_data = {
        'Metric': [
            'Planned Runtime (hours)',
            'Downtime (hours)', 
            'Operating Time (hours)',
            'Actual Output (units)',
            'Target Output (units)',
            'Good Parts',
            'Total Parts',
            'Rejected Parts'
        ],
        'Value': [
            f"{metrics.get('planned_runtime_hours', 0):.1f}",
            f"{metrics.get('downtime_hours', 0):.1f}",
            f"{metrics.get('operating_time_hours', 0):.1f}",
            f"{metrics.get('actual_output', 0):,}",
            f"{metrics.get('target_output', 0):,}",
            f"{metrics.get('good_parts', 0):,}",
            f"{metrics.get('total_parts', 0):,}",
            f"{metrics.get('reject_parts', 0):,}"
        ]
    }
    
    df = pd.DataFrame(metrics_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

# Export functionality
st.header("Export Data")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📊 Export Current Metrics"):
        if oee_breakdown:
            export_data = {
                'timestamp': datetime.now().isoformat(),
                'oee': oee_breakdown['oee'],
                'availability': oee_breakdown['availability'],
                'performance': oee_breakdown['performance'],
                'quality': oee_breakdown['quality'],
                'metrics': oee_breakdown.get('metrics', {})
            }
            
            st.download_button(
                label="Download JSON",
                data=pd.Series(export_data).to_json(indent=2),
                file_name=f"production_metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

with col2:
    if st.button("📈 Export Historical Data"):
        if not hourly_data.empty:
            csv = hourly_data.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"production_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

with col3:
    if st.button("📋 Generate Report"):
        st.info("Report generation feature - integrate with your reporting system")

# Auto-refresh logic
if refresh_rate != 'Off':
    refresh_seconds = {
        '30 seconds': 30,
        '1 minute': 60,
        '5 minutes': 300
    }
    
    import time
    time.sleep(refresh_seconds[refresh_rate])
    st.rerun()
