import random
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

class SmartFactoryDataGenerator:
    """Generates simulated smart factory data for dashboard demonstration"""
    
    def __init__(self):
        self.production_lines = ["Line A", "Line B", "Line C", "Line D"]
        self.iot_devices = [
            {"id": "TEMP_001", "type": "Temperature Sensor", "location": "Line A"},
            {"id": "VIBR_002", "type": "Vibration Sensor", "location": "Line A"},
            {"id": "TEMP_003", "type": "Temperature Sensor", "location": "Line B"},
            {"id": "PRES_004", "type": "Pressure Sensor", "location": "Line B"},
            {"id": "TEMP_005", "type": "Temperature Sensor", "location": "Line C"},
            {"id": "FLOW_006", "type": "Flow Sensor", "location": "Line C"},
            {"id": "TEMP_007", "type": "Temperature Sensor", "location": "Line D"},
            {"id": "VIBR_008", "type": "Vibration Sensor", "location": "Line D"},
        ]
        self.last_update = datetime.now()
    
    def generate_new_data(self):
        """Force generation of new data"""
        self.last_update = datetime.now()
    
    def get_current_data(self, selected_lines=None):
        """Generate current production data for selected lines"""
        if selected_lines is None:
            selected_lines = self.production_lines
        
        current_data = []
        
        for line in selected_lines:
            # Simulate realistic production metrics
            base_efficiency = 0.85 + random.uniform(-0.15, 0.10)
            
            data = {
                "production_line": line,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "target_production": random.randint(800, 1200),
                "actual_production": 0,
                "availability": max(0, min(100, random.normalvariate(92, 5))),
                "performance": max(0, min(100, random.normalvariate(88, 8))),
                "quality": max(0, min(100, random.normalvariate(96, 3))),
                "downtime_minutes": random.randint(0, 30),
                "defect_count": random.randint(0, 15),
                "cycle_time": random.normalvariate(45, 5),
                "temperature": random.normalvariate(65, 3),
                "pressure": random.normalvariate(2.5, 0.2),
                "vibration": random.normalvariate(0.5, 0.1),
                "energy_consumption": random.normalvariate(150, 20)
            }
            
            # Calculate actual production based on availability and performance
            data["actual_production"] = int(
                data["target_production"] * 
                (data["availability"] / 100) * 
                (data["performance"] / 100)
            )
            
            # Calculate OEE
            data["oee"] = (data["availability"] * data["performance"] * data["quality"]) / 10000
            
            # Determine status
            if data["oee"] >= 85:
                data["status"] = "Optimal"
            elif data["oee"] >= 70:
                data["status"] = "Good"
            elif data["oee"] >= 50:
                data["status"] = "Warning"
            else:
                data["status"] = "Critical"
            
            current_data.append(data)
        
        return current_data
    
    def get_historical_data(self, time_range, selected_lines=None):
        """Generate historical production data"""
        if selected_lines is None:
            selected_lines = self.production_lines
        
        # Convert time range to hours
        time_mapping = {
            "Last Hour": 1,
            "Last 4 Hours": 4,
            "Last 8 Hours": 8,
            "Last 24 Hours": 24
        }
        
        hours = time_mapping.get(time_range, 4)
        intervals = hours * 6  # 10-minute intervals
        
        historical_data = []
        
        for i in range(intervals):
            timestamp = datetime.now() - timedelta(minutes=10 * (intervals - i))
            
            for line in selected_lines:
                # Add some time-based variation
                time_factor = 1 + 0.1 * np.sin(2 * np.pi * i / 36)  # Daily cycle
                
                data = {
                    "production_line": line,
                    "timestamp": timestamp,
                    "oee": max(40, min(95, random.normalvariate(82, 8) * time_factor)),
                    "availability": max(70, min(100, random.normalvariate(92, 5) * time_factor)),
                    "performance": max(60, min(100, random.normalvariate(88, 8) * time_factor)),
                    "quality": max(80, min(100, random.normalvariate(96, 3))),
                    "throughput": random.randint(80, 120),
                    "downtime": random.randint(0, 20)
                }
                
                historical_data.append(data)
        
        return historical_data
    
    def get_iot_device_data(self):
        """Generate IoT device monitoring data"""
        iot_data = []
        
        for device in self.iot_devices:
            # Simulate device health and metrics
            health_score = random.normalvariate(95, 5)
            health_score = max(0, min(100, health_score))
            
            data = {
                "device_id": device["id"],
                "device_type": device["type"],
                "location": device["location"],
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": "Online" if health_score > 80 else "Warning" if health_score > 60 else "Offline",
                "health_score": round(health_score, 1),
                "battery_level": random.randint(20, 100) if device["type"] != "Temperature Sensor" else None,
                "signal_strength": random.randint(-80, -30),
                "last_maintenance": (datetime.now() - timedelta(days=random.randint(1, 30))).strftime("%Y-%m-%d"),
                "next_maintenance": (datetime.now() + timedelta(days=random.randint(1, 60))).strftime("%Y-%m-%d")
            }
            
            # Add sensor-specific readings
            if device["type"] == "Temperature Sensor":
                data["reading"] = round(random.normalvariate(65, 3), 1)
                data["unit"] = "°C"
            elif device["type"] == "Vibration Sensor":
                data["reading"] = round(random.normalvariate(0.5, 0.1), 2)
                data["unit"] = "mm/s"
            elif device["type"] == "Pressure Sensor":
                data["reading"] = round(random.normalvariate(2.5, 0.2), 2)
                data["unit"] = "bar"
            elif device["type"] == "Flow Sensor":
                data["reading"] = round(random.normalvariate(150, 15), 1)
                data["unit"] = "L/min"
            
            iot_data.append(data)
        
        return iot_data
