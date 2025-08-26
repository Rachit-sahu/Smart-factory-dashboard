import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(
    page_title="IoT Devices",
    page_icon="📡",
    layout="wide"
)

st.title("📡 IoT Device Monitoring")

# Get IoT connector from session state
iot_connector = st.session_state.get('iot_connector')

if not iot_connector:
    st.error("IoT connector not initialized. Please return to the main dashboard.")
    st.stop()

# Control panel
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 Refresh Device Status"):
        st.rerun()

with col2:
    auto_refresh = st.toggle("Auto Refresh", value=True)

with col3:
    refresh_interval = st.selectbox(
        "Refresh Interval",
        options=[10, 30, 60, 300],
        index=1,
        format_func=lambda x: f"{x} seconds"
    )

# Connection status overview
st.header("📶 Connection Status")

connection_status = iot_connector.get_connection_status()

col1, col2, col3, col4 = st.columns(4)

with col1:
    api_status = "✅ Connected" if connection_status.get('api_connected', False) else "❌ Disconnected"
    st.metric(
        label="API Connection",
        value=api_status
    )

with col2:
    mqtt_status = "✅ Connected" if connection_status.get('mqtt_connected', False) else "❌ Disconnected"
    st.metric(
        label="MQTT Broker",
        value=mqtt_status
    )

with col3:
    configured_connections = 0
    if connection_status.get('api_configured', False):
        configured_connections += 1
    if connection_status.get('mqtt_configured', False):
        configured_connections += 1
    
    st.metric(
        label="Configured Connections",
        value=f"{configured_connections}/2"
    )

with col4:
    last_check = connection_status.get('last_check', '')
    if last_check:
        check_time = datetime.fromisoformat(last_check.replace('Z', '+00:00'))
        st.metric(
            label="Last Check",
            value=check_time.strftime("%H:%M:%S")
        )

# Equipment status monitoring
st.header("🏭 Equipment Status")

equipment_status = iot_connector.get_equipment_status()

if not equipment_status.empty:
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution
        status_counts = equipment_status['status'].value_counts()
        
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Equipment Status Distribution",
            color_discrete_map={
                'Running': '#00CC96',
                'Idle': '#FFA15A', 
                'Maintenance': '#EF553B',
                'Error': '#AB63FA',
                'Offline': '#636EFA'
            }
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Status summary metrics
        total_equipment = len(equipment_status)
        running_count = len(equipment_status[equipment_status['status'] == 'Running'])
        error_count = len(equipment_status[equipment_status['status'] == 'Error'])
        maintenance_count = len(equipment_status[equipment_status['status'] == 'Maintenance'])
        
        st.subheader("Status Summary")
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Total Equipment", total_equipment)
            st.metric("Running", running_count)
        with col_b:
            st.metric("In Error", error_count)
            st.metric("Maintenance", maintenance_count)
        
        # Availability percentage
        if total_equipment > 0:
            availability = (running_count / total_equipment) * 100
            st.metric(
                "Equipment Availability",
                f"{availability:.1f}%",
                delta=f"{availability - 85:.1f}%"
            )
    
    # Equipment details table
    st.subheader("Equipment Details")
    
    # Add status indicators
    def status_indicator(status):
        indicators = {
            'Running': '🟢',
            'Idle': '🟡',
            'Maintenance': '🔧',
            'Error': '🔴',
            'Offline': '⚫'
        }
        return indicators.get(status, '❓')
    
    if 'status' in equipment_status.columns:
        equipment_status['Status'] = equipment_status['status'].apply(status_indicator) + ' ' + equipment_status['status']
    
    # Display table with formatted columns
    display_columns = []
    if 'equipment_id' in equipment_status.columns:
        display_columns.append('equipment_id')
    if 'Status' in equipment_status.columns:
        display_columns.append('Status')
    if 'location' in equipment_status.columns:
        display_columns.append('location')
    if 'last_update' in equipment_status.columns:
        display_columns.append('last_update')
    
    if display_columns:
        st.dataframe(
            equipment_status[display_columns],
            use_container_width=True,
            hide_index=True
        )

else:
    st.warning("⚠️ No equipment status data available.")
    st.info("Please check your IoT connections in the Configuration page.")

# Device health monitoring
st.header("💚 Device Health Monitoring")

device_health = iot_connector.get_device_health()

if not device_health.empty:
    # Health metrics overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'battery_level' in device_health.columns:
            avg_battery = device_health['battery_level'].mean()
            low_battery_count = len(device_health[device_health['battery_level'] < 20])
            st.metric(
                "Avg Battery Level",
                f"{avg_battery:.1f}%",
                delta=f"{low_battery_count} low" if low_battery_count > 0 else None
            )
    
    with col2:
        if 'signal_strength' in device_health.columns:
            avg_signal = device_health['signal_strength'].mean()
            weak_signal_count = len(device_health[device_health['signal_strength'] < -70])
            st.metric(
                "Avg Signal Strength",
                f"{avg_signal:.1f} dBm",
                delta=f"{weak_signal_count} weak" if weak_signal_count > 0 else None
            )
    
    with col3:
        if 'temperature' in device_health.columns:
            avg_temp = device_health['temperature'].mean()
            high_temp_count = len(device_health[device_health['temperature'] > 60])
            st.metric(
                "Avg Temperature",
                f"{avg_temp:.1f}°C",
                delta=f"{high_temp_count} high" if high_temp_count > 0 else None
            )
    
    with col4:
        healthy_devices = len(device_health[
            (device_health.get('battery_level', 100) > 20) &
            (device_health.get('signal_strength', -50) > -70) &
            (device_health.get('temperature', 25) < 60)
        ])
        total_devices = len(device_health)
        health_percentage = (healthy_devices / total_devices * 100) if total_devices > 0 else 0
        
        st.metric(
            "Device Health",
            f"{health_percentage:.1f}%",
            delta=f"{healthy_devices}/{total_devices} healthy"
        )
    
    # Device health charts
    col1, col2 = st.columns(2)
    
    with col1:
        if 'battery_level' in device_health.columns:
            fig = px.histogram(
                device_health,
                x='battery_level',
                title='Battery Level Distribution',
                nbins=20,
                color_discrete_sequence=['#1f77b4']
            )
            fig.add_vline(x=20, line_dash="dash", line_color="red", 
                         annotation_text="Low Battery Threshold")
            fig.update_layout(
                xaxis_title="Battery Level (%)",
                yaxis_title="Number of Devices",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if 'signal_strength' in device_health.columns:
            fig = px.histogram(
                device_health,
                x='signal_strength',
                title='Signal Strength Distribution',
                nbins=20,
                color_discrete_sequence=['#2ca02c']
            )
            fig.add_vline(x=-70, line_dash="dash", line_color="red",
                         annotation_text="Weak Signal Threshold")
            fig.update_layout(
                xaxis_title="Signal Strength (dBm)",
                yaxis_title="Number of Devices",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Device health table
    st.subheader("Device Health Details")
    
    def health_indicator(row):
        battery_ok = row.get('battery_level', 100) > 20
        signal_ok = row.get('signal_strength', -50) > -70
        temp_ok = row.get('temperature', 25) < 60
        
        if battery_ok and signal_ok and temp_ok:
            return '🟢 Healthy'
        elif battery_ok and signal_ok:
            return '🟡 Warning'
        else:
            return '🔴 Critical'
    
    if not device_health.empty:
        device_health['Health Status'] = device_health.apply(health_indicator, axis=1)
        
        # Format the display
        display_cols = ['device_id', 'Health Status']
        if 'battery_level' in device_health.columns:
            display_cols.append('battery_level')
        if 'signal_strength' in device_health.columns:
            display_cols.append('signal_strength')
        if 'temperature' in device_health.columns:
            display_cols.append('temperature')
        if 'last_communication' in device_health.columns:
            display_cols.append('last_communication')
        
        available_cols = [col for col in display_cols if col in device_health.columns]
        if available_cols:
            st.dataframe(
                device_health[available_cols],
                use_container_width=True,
                hide_index=True
            )

else:
    st.info("📊 Device health data will appear here when available.")

# Sensor data monitoring
st.header("📊 Sensor Data Monitoring")

col1, col2 = st.columns(2)

with col1:
    equipment_filter = st.selectbox(
        "Select Equipment",
        options=['All Equipment'] + list(equipment_status.get('equipment_id', []).unique()) if not equipment_status.empty else ['All Equipment'],
        index=0
    )

with col2:
    sensor_type_filter = st.selectbox(
        "Select Sensor Type",
        options=['All Sensors', 'Temperature', 'Pressure', 'Vibration', 'Current', 'Voltage'],
        index=0
    )

# Get sensor data
equipment_id = None if equipment_filter == 'All Equipment' else equipment_filter
sensor_type = None if sensor_type_filter == 'All Sensors' else sensor_type_filter.lower()

sensor_data = iot_connector.get_sensor_data(equipment_id=equipment_id, sensor_type=sensor_type, hours=24)

if not sensor_data.empty:
    # Sensor data trends
    if 'sensor_type' in sensor_data.columns:
        sensor_types = sensor_data['sensor_type'].unique()
        
        for i, s_type in enumerate(sensor_types[:4]):  # Limit to 4 charts
            sensor_subset = sensor_data[sensor_data['sensor_type'] == s_type]
            
            if not sensor_subset.empty:
                fig = px.line(
                    sensor_subset,
                    x='timestamp',
                    y='value',
                    color='equipment_id' if 'equipment_id' in sensor_subset.columns else None,
                    title=f"{s_type.title()} Sensor Readings",
                    markers=True
                )
                
                if 'unit' in sensor_subset.columns and len(sensor_subset['unit'].unique()) == 1:
                    unit = sensor_subset['unit'].iloc[0]
                    fig.update_layout(yaxis_title=f"Value ({unit})")
                
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
else:
    st.info("📈 Sensor data trends will appear here when data is available.")

# Device control panel
st.header("🎛️ Device Control Panel")

if not equipment_status.empty:
    st.subheader("Send Commands")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_equipment = st.selectbox(
            "Select Equipment",
            options=equipment_status.get('equipment_id', []).tolist() if 'equipment_id' in equipment_status.columns else [],
            key="control_equipment"
        )
    
    with col2:
        command = st.selectbox(
            "Select Command",
            options=['start', 'stop', 'pause', 'reset', 'maintenance_mode'],
            format_func=lambda x: x.replace('_', ' ').title()
        )
    
    with col3:
        st.write("")  # Spacing
        st.write("")  # More spacing
        if st.button("📤 Send Command"):
            if selected_equipment:
                success = iot_connector.send_command(selected_equipment, command)
                if success:
                    st.success(f"✅ Command '{command}' sent to {selected_equipment}")
                    # Wait a moment then refresh
                    import time
                    time.sleep(2)
                    st.rerun()
                else:
                    st.error(f"❌ Failed to send command to {selected_equipment}")
            else:
                st.warning("Please select equipment first")

# Alerts and notifications
st.header("🚨 Device Alerts")

# Create alerts based on device health
alerts = []

if not device_health.empty:
    # Battery alerts
    if 'battery_level' in device_health.columns:
        low_battery = device_health[device_health['battery_level'] < 20]
        for _, device in low_battery.iterrows():
            alerts.append({
                'severity': 'warning',
                'device_id': device.get('device_id', 'Unknown'),
                'message': f"Low battery level: {device['battery_level']:.1f}%",
                'timestamp': datetime.now()
            })
    
    # Signal strength alerts
    if 'signal_strength' in device_health.columns:
        weak_signal = device_health[device_health['signal_strength'] < -70]
        for _, device in weak_signal.iterrows():
            alerts.append({
                'severity': 'warning',
                'device_id': device.get('device_id', 'Unknown'),
                'message': f"Weak signal strength: {device['signal_strength']:.1f} dBm",
                'timestamp': datetime.now()
            })
    
    # Temperature alerts
    if 'temperature' in device_health.columns:
        high_temp = device_health[device_health['temperature'] > 60]
        for _, device in high_temp.iterrows():
            alerts.append({
                'severity': 'critical',
                'device_id': device.get('device_id', 'Unknown'),
                'message': f"High temperature: {device['temperature']:.1f}°C",
                'timestamp': datetime.now()
            })

# Equipment status alerts
if not equipment_status.empty and 'status' in equipment_status.columns:
    error_equipment = equipment_status[equipment_status['status'] == 'Error']
    for _, equipment in error_equipment.iterrows():
        alerts.append({
            'severity': 'critical',
            'device_id': equipment.get('equipment_id', 'Unknown'),
            'message': "Equipment in error state",
            'timestamp': datetime.now()
        })

# Display alerts
if alerts:
    for alert in alerts:
        severity = alert.get('severity', 'info')
        device_id = alert.get('device_id', 'Unknown')
        message = alert.get('message', 'No message')
        
        if severity == 'critical':
            st.error(f"🔴 **{device_id}**: {message}")
        elif severity == 'warning':
            st.warning(f"🟡 **{device_id}**: {message}")
        else:
            st.info(f"🔵 **{device_id}**: {message}")
else:
    st.success("✅ No active device alerts")

# Export device data
st.header("📊 Export Device Data")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📋 Export Equipment Status"):
        if not equipment_status.empty:
            csv = equipment_status.to_csv(index=False)
            st.download_button(
                label="Download Equipment Status",
                data=csv,
                file_name=f"equipment_status_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

with col2:
    if st.button("💚 Export Device Health"):
        if not device_health.empty:
            csv = device_health.to_csv(index=False)
            st.download_button(
                label="Download Device Health",
                data=csv,
                file_name=f"device_health_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

with col3:
    if st.button("📊 Export Sensor Data"):
        if not sensor_data.empty:
            csv = sensor_data.to_csv(index=False)
            st.download_button(
                label="Download Sensor Data",
                data=csv,
                file_name=f"sensor_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

# Auto-refresh logic
if auto_refresh:
    import time
    time.sleep(refresh_interval)
    st.rerun()
