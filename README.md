🏭 **Smart Factory Monitoring Dashboard**

A Streamlit-based smart factory monitoring system for real-time production tracking, OEE analysis, and IoT device monitoring. The dashboard helps operations managers track efficiency, identify bottlenecks, and maintain optimal equipment performance across multiple production lines.

📌 **Features**

✅ Real-Time Monitoring – Live updates of production metrics and IoT sensor readings
✅ OEE Analysis – Availability, Performance, and Quality calculation using industry standards
✅ IoT Device Integration – Support for temperature, vibration, pressure, and flow sensors
✅ Alert System – Four-tier alerts (Low → Critical) with rolling 24-hour history
✅ Interactive Visualizations – Plotly-powered charts for production trends & downtime patterns
✅ Configurable Data Sources – Works with simulated data, APIs, or databases

🏗️ **System Architecture**
🔹 **Frontend**

Built with Streamlit (multi-page navigation, wide layout, sidebar controls)

Plotly for interactive, real-time visualizations

Modular pages: Production Overview, OEE Analysis, IoT Devices, Downtime Analysis, Settings

🔹 **Backend**

Modular design (data generation, OEE calculations, alerts, dashboard components)

Session state for maintaining preferences & component instances

Real-time updates with configurable auto-refresh intervals

🔹 **Data Management**

Pandas DataFrames for structured metrics

Flexible sources: API, database, or file-based input

Simulated smart factory data generator (default demo mode)

🔹 **OEE Engine**

Calculates Availability, Performance, Quality

Weighted averages for multiple lines

Trend analysis with historical tracking

🔹 **IoT Integration**

API & MQTT connectivity

Centralized device health monitoring

Connection resilience with timeout handling

⚡ **Tech Stack**

Framework: Streamlit

Data: Pandas, NumPy

Visualization: Plotly (Express + Graph Objects)

Integration: REST API / Database / MQTT (optional)

📂 **Project Structure**
smart-factory-dashboard/
│── app.py                # Main Streamlit entrypoint
│── pages/                # Multi-page views (OEE, IoT, downtime, etc.)
│── modules/              # Core logic (data generation, OEE, alerts)
│── config/               # Environment & settings
│── requirements.txt      # Python dependencies
│── README.md             # Project documentation

🚀 **Getting Started**
1️⃣ Clone the repo
git clone https://github.com/your-username/smart-factory-dashboard.git
cd smart-factory-dashboard

2️⃣ Install dependencies
pip install -r requirements.txt

3️⃣ Run the app
streamlit run app.py

🔑 **Environment Configuration**

The app supports flexible configuration via environment variables.

Variable	Description	Required
FACTORY_API_KEY	API key for production data	Optional
PRODUCTION_API_URL	API endpoint for production data	Optional
DATABASE_URL	Database connection string	Optional
IOT_API_KEY	IoT platform API key	Optional
IOT_ENDPOINT	IoT API endpoint	Optional
MQTT_BROKER	MQTT broker address	Optional
MQTT_PORT	MQTT broker port	Optional

If no external configs are set, the dashboard runs in simulation mode with mock data.

🤝 **Contributing**

Fork the repository

Create a new branch (feature/new-page)

Commit your changes (git commit -m "Add downtime analysis page")

Push and create a Pull Request

📜 **License**

This project is licensed under the MIT License – feel free to use and modify.
