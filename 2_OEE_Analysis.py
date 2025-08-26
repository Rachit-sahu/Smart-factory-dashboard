import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

st.set_page_config(
    page_title="OEE Analysis",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ OEE Analysis")

# Get data from session state
data_manager = st.session_state.get('data_manager')
oee_calculator = st.session_state.get('oee_calculator')

if not data_manager or not oee_calculator:
    st.error("Data manager not initialized. Please return to the main dashboard.")
    st.stop()

# Analysis parameters
col1, col2, col3 = st.columns(3)

with col1:
    analysis_period = st.selectbox(
        "Analysis Period",
        options=['Last 24 Hours', 'Last 3 Days', 'Last Week', 'Last Month'],
        index=0
    )

with col2:
    target_oee = st.number_input(
        "Target OEE (%)",
        min_value=50.0,
        max_value=100.0,
        value=75.0,
        step=1.0
    )

with col3:
    if st.button("🔄 Refresh Analysis"):
        st.rerun()

# Convert analysis period to hours
period_mapping = {
    'Last 24 Hours': 24,
    'Last 3 Days': 72,
    'Last Week': 168,
    'Last Month': 720
}
hours = period_mapping[analysis_period]

# Get production data
production_data = data_manager.get_current_production_data()

if production_data.empty:
    st.warning("⚠️ No production data available for OEE analysis.")
    st.info("Please check your data connections in the Configuration page.")
    st.stop()

# Current OEE overview
st.header("Current OEE Overview")

oee_breakdown = oee_calculator.get_oee_breakdown(production_data)

if oee_breakdown:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        current_oee = oee_breakdown['oee']
        oee_status = "🟢 Excellent" if current_oee >= 85 else "🟡 Good" if current_oee >= 75 else "🔴 Needs Improvement"
        st.metric(
            label="Current OEE",
            value=f"{current_oee:.1f}%",
            delta=f"{current_oee - target_oee:.1f}%"
        )
        st.caption(oee_status)
    
    with col2:
        availability = oee_breakdown['availability']
        avail_status = "🟢 Excellent" if availability >= 90 else "🟡 Good" if availability >= 85 else "🔴 Poor"
        st.metric(
            label="Availability",
            value=f"{availability:.1f}%"
        )
        st.caption(avail_status)
    
    with col3:
        performance = oee_breakdown['performance']
        perf_status = "🟢 Excellent" if performance >= 95 else "🟡 Good" if performance >= 90 else "🔴 Poor"
        st.metric(
            label="Performance",
            value=f"{performance:.1f}%"
        )
        st.caption(perf_status)
    
    with col4:
        quality = oee_breakdown['quality']
        qual_status = "🟢 Excellent" if quality >= 99 else "🟡 Good" if quality >= 95 else "🔴 Poor"
        st.metric(
            label="Quality",
            value=f"{quality:.1f}%"
        )
        st.caption(qual_status)

# OEE visualization
st.header("OEE Component Analysis")

if oee_breakdown:
    col1, col2 = st.columns(2)
    
    with col1:
        # Waterfall chart showing OEE calculation
        fig = go.Figure()
        
        categories = ['Availability', 'Performance', 'Quality', 'Overall OEE']
        values = [
            oee_breakdown['availability'],
            oee_breakdown['performance'],
            oee_breakdown['quality'],
            oee_breakdown['oee']
        ]
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        
        for i, (cat, val, color) in enumerate(zip(categories, values, colors)):
            fig.add_trace(go.Bar(
                x=[cat],
                y=[val],
                name=cat,
                marker_color=color,
                text=f"{val:.1f}%",
                textposition='auto',
                showlegend=False
            ))
        
        # Add target line
        fig.add_hline(y=target_oee, line_dash="dash", line_color="red",
                     annotation_text=f"Target ({target_oee}%)")
        
        fig.update_layout(
            title="OEE Components vs Target",
            yaxis_title="Percentage (%)",
            height=400,
            yaxis=dict(range=[0, 100])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Gauge chart for current OEE
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = oee_breakdown['oee'],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Current OEE"},
            delta = {'reference': target_oee, 'suffix': "%"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "#1f77b4"},
                'steps': [
                    {'range': [0, 50], 'color': "#ffcccc"},
                    {'range': [50, 75], 'color': "#ffffcc"},
                    {'range': [75, 85], 'color': "#ccffcc"},
                    {'range': [85, 100], 'color': "#ccffff"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': target_oee
                }
            }
        ))
        
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

# Loss analysis
st.header("Production Loss Analysis")

if oee_breakdown and 'losses' in oee_breakdown:
    losses = oee_breakdown['losses']
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Loss breakdown pie chart
        loss_types = []
        loss_values = []
        
        if losses.get('availability_loss', 0) > 0:
            loss_types.append('Availability Loss')
            loss_values.append(losses['availability_loss'])
        
        if losses.get('performance_loss', 0) > 0:
            loss_types.append('Performance Loss')
            loss_values.append(losses['performance_loss'])
        
        if losses.get('quality_loss', 0) > 0:
            loss_types.append('Quality Loss')
            loss_values.append(losses['quality_loss'])
        
        if loss_types:
            fig = px.pie(
                values=loss_values,
                names=loss_types,
                title="Production Loss Distribution",
                color_discrete_map={
                    'Availability Loss': '#d62728',
                    'Performance Loss': '#ff7f0e',
                    'Quality Loss': '#8c564b'
                }
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("🎉 No significant production losses detected!")
    
    with col2:
        # Loss impact table
        loss_data = {
            'Loss Type': ['Availability Loss', 'Performance Loss', 'Quality Loss'],
            'Current (%)': [
                f"{losses.get('availability_loss', 0):.1f}",
                f"{losses.get('performance_loss', 0):.1f}",
                f"{losses.get('quality_loss', 0):.1f}"
            ],
            'Impact': [],
            'Priority': []
        }
        
        # Determine impact and priority
        for loss_type in ['availability_loss', 'performance_loss', 'quality_loss']:
            loss_val = losses.get(loss_type, 0)
            
            if loss_val >= 20:
                impact = "High"
                priority = "🔴 Critical"
            elif loss_val >= 10:
                impact = "Medium"
                priority = "🟡 High"
            elif loss_val >= 5:
                impact = "Low"
                priority = "🟢 Medium"
            else:
                impact = "Minimal"
                priority = "✅ Low"
            
            loss_data['Impact'].append(impact)
            loss_data['Priority'].append(priority)
        
        st.subheader("Loss Impact Analysis")
        df = pd.DataFrame(loss_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

# World-class comparison
st.header("World-Class OEE Comparison")

world_class_analysis = oee_calculator.calculate_world_class_gaps(production_data)

if world_class_analysis:
    col1, col2 = st.columns(2)
    
    with col1:
        # Current vs World-class comparison
        categories = ['OEE', 'Availability', 'Performance', 'Quality']
        current_values = [
            world_class_analysis['current']['oee'],
            world_class_analysis['current']['availability'],
            world_class_analysis['current']['performance'],
            world_class_analysis['current']['quality']
        ]
        world_class_values = [
            world_class_analysis['world_class']['oee'],
            world_class_analysis['world_class']['availability'],
            world_class_analysis['world_class']['performance'],
            world_class_analysis['world_class']['quality']
        ]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=categories,
            y=current_values,
            name='Current',
            marker_color='#1f77b4',
            text=[f"{v:.1f}%" for v in current_values],
            textposition='auto'
        ))
        
        fig.add_trace(go.Bar(
            x=categories,
            y=world_class_values,
            name='World-Class',
            marker_color='#2ca02c',
            text=[f"{v:.1f}%" for v in world_class_values],
            textposition='auto'
        ))
        
        fig.update_layout(
            title="Current vs World-Class Performance",
            yaxis_title="Percentage (%)",
            height=400,
            yaxis=dict(range=[0, 100]),
            barmode='group'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Improvement potential
        st.subheader("Improvement Potential")
        
        gaps = world_class_analysis['gaps']
        
        improvement_data = {
            'Metric': ['OEE', 'Availability', 'Performance', 'Quality'],
            'Current (%)': [
                f"{world_class_analysis['current']['oee']:.1f}",
                f"{world_class_analysis['current']['availability']:.1f}",
                f"{world_class_analysis['current']['performance']:.1f}",
                f"{world_class_analysis['current']['quality']:.1f}"
            ],
            'World-Class (%)': [
                f"{world_class_analysis['world_class']['oee']:.1f}",
                f"{world_class_analysis['world_class']['availability']:.1f}",
                f"{world_class_analysis['world_class']['performance']:.1f}",
                f"{world_class_analysis['world_class']['quality']:.1f}"
            ],
            'Gap (%)': [
                f"{gaps['oee_gap']:.1f}",
                f"{gaps['availability_gap']:.1f}",
                f"{gaps['performance_gap']:.1f}",
                f"{gaps['quality_gap']:.1f}"
            ]
        }
        
        df = pd.DataFrame(improvement_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

# Historical OEE trend
st.header("Historical OEE Trend")

historical_oee = oee_calculator.calculate_historical_oee(production_data, hours)

if not historical_oee.empty:
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=historical_oee['timestamp'],
        y=historical_oee['oee'],
        mode='lines+markers',
        name='OEE',
        line=dict(color='#1f77b4', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=historical_oee['timestamp'],
        y=historical_oee['availability'],
        mode='lines',
        name='Availability',
        line=dict(color='#ff7f0e', width=1)
    ))
    
    fig.add_trace(go.Scatter(
        x=historical_oee['timestamp'],
        y=historical_oee['performance'],
        mode='lines',
        name='Performance',
        line=dict(color='#2ca02c', width=1)
    ))
    
    fig.add_trace(go.Scatter(
        x=historical_oee['timestamp'],
        y=historical_oee['quality'],
        mode='lines',
        name='Quality',
        line=dict(color='#d62728', width=1)
    ))
    
    # Add target line
    fig.add_hline(y=target_oee, line_dash="dash", line_color="red",
                 annotation_text=f"Target OEE ({target_oee}%)")
    
    fig.update_layout(
        title=f"OEE Trend Analysis - {analysis_period}",
        xaxis_title="Time",
        yaxis_title="Percentage (%)",
        height=500,
        yaxis=dict(range=[0, 100]),
        showlegend=True
    )
    
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Historical OEE data is being calculated. Please check back in a moment.")

# Key insights and recommendations
st.header("📋 Key Insights & Recommendations")

if oee_breakdown:
    insights = []
    
    current_oee = oee_breakdown['oee']
    availability = oee_breakdown['availability']
    performance = oee_breakdown['performance']
    quality = oee_breakdown['quality']
    
    # OEE insights
    if current_oee >= 85:
        insights.append("✅ **Excellent OEE Performance** - Your equipment is operating at world-class levels!")
    elif current_oee >= 75:
        insights.append("✅ **Good OEE Performance** - You're meeting industry standards with room for optimization.")
    else:
        insights.append("⚠️ **OEE Below Target** - Focus on the lowest performing component for maximum impact.")
    
    # Component-specific insights
    if availability < 85:
        insights.append("🔧 **Availability Issue** - Reduce unplanned downtime through preventive maintenance.")
    
    if performance < 90:
        insights.append("⚡ **Performance Gap** - Optimize cycle times and reduce minor stoppages.")
    
    if quality < 95:
        insights.append("🎯 **Quality Concern** - Implement quality control measures to reduce defects.")
    
    # Priority recommendations
    lowest_component = min([
        ('Availability', availability),
        ('Performance', performance),
        ('Quality', quality)
    ], key=lambda x: x[1])
    
    insights.append(f"🎯 **Priority Focus** - {lowest_component[0]} ({lowest_component[1]:.1f}%) offers the greatest improvement opportunity.")
    
    for insight in insights:
        st.markdown(insight)

# Export OEE analysis
st.header("📊 Export Analysis")

col1, col2 = st.columns(2)

with col1:
    if st.button("📈 Export OEE Report"):
        if oee_breakdown and world_class_analysis:
            export_data = {
                'timestamp': datetime.now().isoformat(),
                'analysis_period': analysis_period,
                'target_oee': target_oee,
                'current_performance': oee_breakdown,
                'world_class_comparison': world_class_analysis,
                'historical_trend': historical_oee.to_dict('records') if not historical_oee.empty else []
            }
            
            st.download_button(
                label="Download Detailed Analysis",
                data=pd.Series(export_data).to_json(indent=2),
                file_name=f"oee_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

with col2:
    if st.button("📋 Export Summary Report"):
        if oee_breakdown:
            summary_data = {
                'Analysis Date': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                'Period': [analysis_period],
                'Current OEE (%)': [f"{oee_breakdown['oee']:.1f}"],
                'Target OEE (%)': [f"{target_oee:.1f}"],
                'Availability (%)': [f"{oee_breakdown['availability']:.1f}"],
                'Performance (%)': [f"{oee_breakdown['performance']:.1f}"],
                'Quality (%)': [f"{oee_breakdown['quality']:.1f}"],
                'Status': ['Above Target' if oee_breakdown['oee'] >= target_oee else 'Below Target']
            }
            
            df = pd.DataFrame(summary_data)
            csv = df.to_csv(index=False)
            
            st.download_button(
                label="Download Summary CSV",
                data=csv,
                file_name=f"oee_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
