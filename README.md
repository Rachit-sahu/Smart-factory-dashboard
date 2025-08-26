🏭 **Smart Factory Monitoring Dashboard**

A Streamlit-based smart factory monitoring system for real-time production tracking, OEE analysis, and IoT device monitoring. The dashboard helps operations managers track efficiency, identify bottlenecks, and maintain optimal equipment performance across multiple production lines.
<img width="1884" height="787" alt="Screenshot (25)" src="https://github.com/user-attachments/assets/3d09ac00-c8e7-4fea-81d1-3de2dfdf5f4b" />
<img width="1903" height="795" alt="Screenshot (27)" src="https://github.com/user-attachments/assets/c6fd1067-bda9-4f9a-8046-a2aa64acd1d6" />
<img width="1874" height="792" alt="Screenshot (26)" src="https://github.com/user-attachments/assets/27f31572-122e-40d2-bae1-ba8e5c5f9f1e" />
<img width="1920" height="791" alt="Screenshot (28)" src="https://github.com/user-attachments/assets/586976d4-090c-4d07-809e-f63f06ee7d9e" />
<img width="1885" height="802" alt="Screenshot (29)" src="https://github.com/user-attachments/assets/a31c55dd-2e37-4ed0-8e64-88d4d7e1f1da" />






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
git clone https://github.com/Rachit-sahu/Smart-factory-dashboard/blob/main/README.md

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
