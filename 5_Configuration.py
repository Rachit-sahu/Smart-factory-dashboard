import streamlit as st
import pandas as pd
import os
import json
from datetime import datetime

st.set_page_config(
    page_title="Configuration",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Smart Factory Dashboard Configuration")

# Get data manager from session state
data_manager = st.session_state.get('data_manager')

if not data_manager:
    st.error("Data manager not initialized. Please return to the main dashboard.")
    st.stop()

# Load current configuration
current_config = data_manager.load_configuration()

# Configuration tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔌 Data Sources", 
    "🎯 Performance Targets", 
    "🚨 Alert Thresholds", 
    "📊 Dashboard Settings",
    "💾 Export/Import"
])

with tab1:
    st.header("Data Source Configuration")
    
    st.markdown("Configure your data sources to connect the dashboard to your manufacturing systems.")
    
    # Data source selection
    col1, col2 = st.columns(2)
    
    with col1:
        data_source_type = st.selectbox(
            "Primary Data Source",
            options=["API", "Database", "File"],
            index=0,
            help="Select your primary data source type"
        )
    
    with col2:
        st.info("💡 Configure environment variables for secure connection details")
    
    # API Configuration
    if data_source_type == "API":
        st.subheader("🌐 API Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            production_api_url = st.text_input(
                "Production API URL",
                value=os.getenv("PRODUCTION_API_URL", ""),
                placeholder="https://api.yourfactory.com/v1",
                help="Base URL for your production data API"
            )
            
            factory_api_key = st.text_input(
                "API Key",
                value="***" if os.getenv("FACTORY_API_KEY") else "",
                type="password",
                help="Set FACTORY_API_KEY environment variable"
            )
        
        with col2:
            st.markdown("**API Endpoints Expected:**")
            st.code("""
GET /production/current
GET /production/hourly
GET /alerts/active
GET /health
            """)
            
            # Test API connection
            if st.button("🔍 Test API Connection"):
                if production_api_url and factory_api_key != "":
                    st.info("Testing API connection...")
                    # Test would be performed by data_manager
                    if data_manager.data_source == "api":
                        test_data = data_manager.get_current_production_data()
                        if not test_data.empty:
                            st.success("✅ API connection successful!")
                        else:
                            st.error("❌ API connection failed. Check your configuration.")
                    else:
                        st.warning("⚠️ Set DATA_SOURCE environment variable to 'api' to test")
                else:
                    st.warning("⚠️ Please provide API URL and Key")
    
    # Database Configuration
    elif data_source_type == "Database":
        st.subheader("🗄️ Database Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            database_url = st.text_input(
                "Database URL",
                value="***" if os.getenv("DATABASE_URL") else "",
                type="password",
                placeholder="postgresql://user:password@host:port/database",
                help="Set DATABASE_URL environment variable"
            )
            
            st.markdown("**Required Tables:**")
            st.code("""
production_metrics
equipment_status  
sensor_data
alerts
            """)
        
        with col2:
            st.markdown("**Database Schema Example:**")
            st.code("""
production_metrics:
- timestamp (datetime)
- production_rate (float)
- target_rate (float)
- actual_output (int)
- planned_output (int)
- good_parts (int)
- total_parts (int)
- downtime_minutes (float)
- planned_runtime_minutes (float)
            """)
            
            if st.button("🔍 Test Database Connection"):
                if database_url:
                    st.info("Testing database connection...")
                    if data_manager.data_source == "database":
                        test_data = data_manager.get_current_production_data()
                        if not test_data.empty:
                            st.success("✅ Database connection successful!")
                        else:
                            st.error("❌ Database connection failed. Check your configuration.")
                    else:
                        st.warning("⚠️ Set DATA_SOURCE environment variable to 'database' to test")
                else:
                    st.warning("⚠️ Please provide Database URL")
    
    # File Configuration
    else:
        st.subheader("📁 File Configuration")
        st.info("File-based data sources are useful for testing and development.")
        
        uploaded_file = st.file_uploader(
            "Upload Production Data (CSV)",
            type=['csv'],
            help="Upload a CSV file with production data"
        )
        
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                st.success(f"✅ File uploaded successfully! ({len(df)} rows)")
                st.dataframe(df.head(), use_container_width=True)
            except Exception as e:
                st.error(f"❌ Error reading file: {str(e)}")
    
    # IoT Configuration
    st.subheader("📡 IoT Device Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        iot_endpoint = st.text_input(
            "IoT Platform Endpoint",
            value=os.getenv("IOT_ENDPOINT", ""),
            placeholder="https://iot.yourfactory.com/api",
            help="IoT platform API endpoint"
        )
        
        iot_api_key = st.text_input(
            "IoT API Key",
            value="***" if os.getenv("IOT_API_KEY") else "",
            type="password",
            help="Set IOT_API_KEY environment variable"
        )
    
    with col2:
        mqtt_broker = st.text_input(
            "MQTT Broker Host",
            value=os.getenv("MQTT_BROKER", ""),
            placeholder="mqtt.yourfactory.com",
            help="MQTT broker hostname"
        )
        
        mqtt_port = st.number_input(
            "MQTT Port",
            value=int(os.getenv("MQTT_PORT", "1883")),
            min_value=1,
            max_value=65535
        )
    
    # Test IoT connection
    if st.button("🔍 Test IoT Connection"):
        iot_connector = st.session_state.get('iot_connector')
        if iot_connector:
            connection_status = iot_connector.get_connection_status()
            if connection_status.get('api_connected') or connection_status.get('mqtt_connected'):
                st.success("✅ IoT connection successful!")
            else:
                st.error("❌ IoT connection failed. Check your configuration.")
        else:
            st.warning("⚠️ IoT connector not initialized")

with tab2:
    st.header("Performance Targets")
    
    st.markdown("Set your performance targets and goals for OEE monitoring.")
    
    col1, col2 = st.columns(2)
    
    # thoughts
I need to create a comprehensive Streamlit-based smart factory monitoring dashboard that tracks production efficiency, OEE, and IoT device performance. The application should provide real-time monitoring capabilities with interactive dashboards, data visualization, and alert systems. Since this is for production use, I'll need to implement proper data structures and calculations for OEE metrics, create mock IoT sensor data simulation (as this appears to be the only case where simulation is appropriate for demonstrating the dashboard functionality), and ensure the interface is suitable for factory operators.

The application will include:
1. Main dashboard with key metrics
2. OEE calculation and display
3. IoT device monitoring
4. Production line status
5. Alert system
6. Historical data analysis
7. Export functionality

I'll structure the code with separate modules for data generation, calculations, and visualization to maintain clean architecture.

# useful_guidelines_from_blueprints
- Place all server configurations in the `.streamlit/config.toml` file
- Server must bind to address "0.0.0.0" and port 5000
- Use `st.rerun()` instead of `experimental_rerun`
- Maintain default font settings unless specifically requested
- Focus on content organization and interactive elements
- Use standard Streamlit functions for application flow control

# directory_structure
```json
[
    {"path": ".streamlit/config.toml", "status": "new"},
    {"path": "app.py", "status": "new"},
    {"path": "modules/data_generator.py", "status": "new"},
    {"path": "modules/oee_calculator.py", "status": "new"},
    {"path": "modules/dashboard_components.py", "status": "new"},
    {"path": "modules/alerts.py", "status": "new"}
]
