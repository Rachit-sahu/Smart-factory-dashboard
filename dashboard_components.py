import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st
from datetime import datetime

class DashboardComponents:
    """Creates various dashboard components and visualizations"""
    
    def __init__(self):
        self.colors = {
            'primary': '#1f77b4',
            'success': '#2ca02c',
            'warning': '#ff7f0e',
            'danger': '#d62728',
            'info': '#17a2b8'
        }
    
    def display_metric_card(self, title, value, trend, icon):
        """Display a metric card with trend indicator"""
        trend_color = "green" if trend >= 0 else "red"
        trend_symbol = "▲" if trend >= 0 else "▼"
        
        st.metric(
            label=f"{icon} {title}",
            value=value,
            delta=f"{trend_symbol} {abs(trend):.1f}%"
        )
    
    def create_production_line_chart(self, production_data):
        """Create production line status chart"""
        df = pd.DataFrame(production_data)
        
        fig = px.bar(
            df,
            x='production_line',
            y='actual_production',
            color='status',
            title='Production Output by Line',
            color_discrete_map={
                'Optimal': self.colors['success'],
                'Good': self.colors['info'],
                'Warning': self.colors['warning'],
                'Critical': self.colors['danger']
            }
        )
        
        fig.update_layout(
            xaxis_title="Production Line",
            yaxis_title="Units Produced",
            height=400
        )
        
        return fig
    
    def create_oee_comparison_chart(self, production_data):
        """Create OEE comparison chart"""
        df = pd.DataFrame(production_data)
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Availability',
            x=df['production_line'],
            y=df['availability'],
            marker_color=self.colors['info']
        ))
        
        fig.add_trace(go.Bar(
            name='Performance',
            x=df['production_line'],
            y=df['performance'],
            marker_color=self.colors['warning']
        ))
        
        fig.add_trace(go.Bar(
            name='Quality',
            x=df['production_line'],
            y=df['quality'],
            marker_color=self.colors['success']
        ))
        
        fig.add_trace(go.Scatter(
            name='OEE',
            x=df['production_line'],
            y=df['oee'],
            mode='lines+markers',
            line=dict(color=self.colors['danger'], width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title='OEE Components Comparison',
            xaxis_title="Production Line",
            yaxis_title="Percentage (%)",
            barmode='group',
            height=400
        )
        
        return fig
    
    def create_historical_trends_chart(self, historical_data):
        """Create historical trends chart"""
        df = pd.DataFrame(historical_data)
        
        if df.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No historical data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False, font=dict(size=16)
            )
            return fig
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('OEE Trends', 'Availability Trends', 'Performance Trends', 'Quality Trends'),
            vertical_spacing=0.1
        )
        
        # Group by production line
        for line in df['production_line'].unique():
            line_data = df[df['production_line'] == line].sort_values('timestamp')
            
            fig.add_trace(
                go.Scatter(
                    x=line_data['timestamp'],
                    y=line_data['oee'],
                    mode='lines',
                    name=f'{line} OEE',
                    showlegend=True
                ),
                row=1, col=1
            )
            
            fig.add_trace(
                go.Scatter(
                    x=line_data['timestamp'],
                    y=line_data['availability'],
                    mode='lines',
                    name=f'{line} Availability',
                    showlegend=False
                ),
                row=1, col=2
            )
            
            fig.add_trace(
                go.Scatter(
                    x=line_data['timestamp'],
                    y=line_data['performance'],
                    mode='lines',
                    name=f'{line} Performance',
                    showlegend=False
                ),
                row=2, col=1
            )
            
            fig.add_trace(
                go.Scatter(
                    x=line_data['timestamp'],
                    y=line_data['quality'],
                    mode='lines',
                    name=f'{line} Quality',
                    showlegend=False
                ),
                row=2, col=2
            )
        
        fig.update_layout(
            height=600,
            title_text="Production Metrics Historical Trends"
        )
        
        return fig
    
    def create_device_status_chart(self, iot_data):
        """Create IoT device status overview chart"""
        df = pd.DataFrame(iot_data)
        
        if df.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No IoT device data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False, font=dict(size=16)
            )
            return fig
        
        status_counts = df['status'].value_counts()
        
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title='IoT Device Status Distribution',
            color_discrete_map={
                'Online': self.colors['success'],
                'Warning': self.colors['warning'],
                'Offline': self.colors['danger']
            }
        )
        
        fig.update_layout(height=400)
        
        return fig
    
    def create_device_health_chart(self, iot_data):
        """Create device health metrics chart"""
        df = pd.DataFrame(iot_data)
        
        if df.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No device health data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False, font=dict(size=16)
            )
            return fig
        
        fig = px.bar(
            df,
            x='device_id',
            y='health_score',
            color='status',
            title='Device Health Scores',
            color_discrete_map={
                'Online': self.colors['success'],
                'Warning': self.colors['warning'],
                'Offline': self.colors['danger']
            }
        )
        
        # Add threshold line
        fig.add_hline(
            y=80,
            line_dash="dash",
            line_color="red",
            annotation_text="Health Threshold"
        )
        
        fig.update_layout(
            xaxis_title="Device ID",
            yaxis_title="Health Score (%)",
            height=400,
            xaxis_tickangle=-45
        )
        
        return fig
    
    def create_downtime_analysis_chart(self, downtime_data):
        """Create downtime analysis chart"""
        df = pd.DataFrame(downtime_data)
        
        if df.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No downtime events in selected period",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False, font=dict(size=16)
            )
            return fig
        
        # Aggregate downtime by reason
        downtime_by_reason = df.groupby('reason')['duration_minutes'].sum().reset_index()
        
        fig = px.bar(
            downtime_by_reason,
            x='reason',
            y='duration_minutes',
            title='Downtime Analysis by Reason',
            color='duration_minutes',
            color_continuous_scale='Reds'
        )
        
        fig.update_layout(
            xaxis_title="Downtime Reason",
            yaxis_title="Total Duration (minutes)",
            height=400,
            xaxis_tickangle=-45
        )
        
        return fig
    
    def create_throughput_gauge(self, current_throughput, target_throughput):
        """Create throughput gauge chart"""
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=current_throughput,
            delta={'reference': target_throughput},
            title={'text': "Throughput (units/hour)"},
            gauge={
                'axis': {'range': [None, target_throughput * 1.2]},
                'bar': {'color': self.colors['primary']},
                'steps': [
                    {'range': [0, target_throughput * 0.7], 'color': self.colors['danger']},
                    {'range': [target_throughput * 0.7, target_throughput * 0.9], 'color': self.colors['warning']},
                    {'range': [target_throughput * 0.9, target_throughput], 'color': self.colors['success']}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': target_throughput
                }
            }
        ))
        
        fig.update_layout(height=300)
        
        return fig
