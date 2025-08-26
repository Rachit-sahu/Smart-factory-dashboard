import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json

class IoTConnector:
    """Manages IoT device connections and data retrieval"""
    
    def __init__(self):
        self.iot_api_key = os.getenv("IOT_API_KEY", "")
        self.iot_endpoint = os.getenv("IOT_ENDPOINT", "")
        self.mqtt_broker = os.getenv("MQTT_BROKER", "")
        self.mqtt_port = int(os.getenv("MQTT_PORT", "1883"))
        self.connection_timeout = 10
        
    def check_connection(self):
        """Check if IoT systems are connected and responding"""
        try:
            if self.iot_endpoint and self.iot_api_key:
                return self._test_api_connection()
            elif self.mqtt_broker:
                return self._test_mqtt_connection()
            else:
                return False
        except Exception as e:
            print(f"Error checking IoT connection: {str(e)}")
            return False
    
    def _test_api_connection(self):
        """Test API connection to IoT platform"""
        try:
            import requests
            
            headers = {
                'Authorization': f'Bearer {self.iot_api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.iot_endpoint}/health",
                headers=headers,
                timeout=self.connection_timeout
            )
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"API connection test failed: {str(e)}")
            return False
    
    def _test_mqtt_connection(self):
        """Test MQTT broker connection"""
        try:
            import paho.mqtt.client as mqtt
            import socket
            
            # Simple socket test to check if broker is reachable
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.connection_timeout)
            result = sock.connect_ex((self.mqtt_broker, self.mqtt_port))
            sock.close()
            
            return result == 0
            
        except Exception as e:
            print(f"MQTT connection test failed: {str(e)}")
            return False
    
    def get_equipment_status(self):
        """Get current status of all equipment"""
        try:
            if self.iot_endpoint and self.iot_api_key:
                return self._fetch_equipment_status_api()
            elif self.mqtt_broker:
                return self._fetch_equipment_status_mqtt()
            else:
                return pd.DataFrame(columns=['equipment_id', 'status', 'last_update', 'location'])
        except Exception as e:
            print(f"Error fetching equipment status: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_equipment_status_api(self):
        """Fetch equipment status via API"""
        try:
            import requests
            
            headers = {
                'Authorization': f'Bearer {self.iot_api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.iot_endpoint}/equipment/status",
                headers=headers,
                timeout=self.connection_timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                if not df.empty and 'last_update' in df.columns:
                    df['last_update'] = pd.to_datetime(df['last_update'])
                return df
            else:
                print(f"Equipment status API returned status {response.status_code}")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error fetching equipment status from API: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_equipment_status_mqtt(self):
        """Fetch equipment status via MQTT (cached data)"""
        try:
            # In a real implementation, this would use MQTT client to subscribe to status topics
            # For now, return empty since we don't have actual data
            return pd.DataFrame(columns=['equipment_id', 'status', 'last_update', 'location'])
        except Exception as e:
            print(f"Error fetching equipment status from MQTT: {str(e)}")
            return pd.DataFrame()
    
    def get_sensor_data(self, equipment_id=None, sensor_type=None, hours=24):
        """Get sensor data for specific equipment or all equipment"""
        try:
            if self.iot_endpoint and self.iot_api_key:
                return self._fetch_sensor_data_api(equipment_id, sensor_type, hours)
            elif self.mqtt_broker:
                return self._fetch_sensor_data_mqtt(equipment_id, sensor_type, hours)
            else:
                return pd.DataFrame(columns=['timestamp', 'equipment_id', 'sensor_type', 'value', 'unit'])
        except Exception as e:
            print(f"Error fetching sensor data: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_sensor_data_api(self, equipment_id, sensor_type, hours):
        """Fetch sensor data via API"""
        try:
            import requests
            
            headers = {
                'Authorization': f'Bearer {self.iot_api_key}',
                'Content-Type': 'application/json'
            }
            
            params = {
                'hours': hours
            }
            
            if equipment_id:
                params['equipment_id'] = equipment_id
            if sensor_type:
                params['sensor_type'] = sensor_type
            
            response = requests.get(
                f"{self.iot_endpoint}/sensors/data",
                headers=headers,
                params=params,
                timeout=self.connection_timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                if not df.empty and 'timestamp' in df.columns:
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                return df
            else:
                print(f"Sensor data API returned status {response.status_code}")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error fetching sensor data from API: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_sensor_data_mqtt(self, equipment_id, sensor_type, hours):
        """Fetch sensor data via MQTT (cached data)"""
        try:
            # In a real implementation, this would retrieve cached MQTT data
            return pd.DataFrame(columns=['timestamp', 'equipment_id', 'sensor_type', 'value', 'unit'])
        except Exception as e:
            print(f"Error fetching sensor data from MQTT: {str(e)}")
            return pd.DataFrame()
    
    def get_device_health(self):
        """Get health metrics for all IoT devices"""
        try:
            if self.iot_endpoint and self.iot_api_key:
                return self._fetch_device_health_api()
            else:
                return pd.DataFrame(columns=[
                    'device_id', 'battery_level', 'signal_strength', 
                    'last_communication', 'status', 'temperature'
                ])
        except Exception as e:
            print(f"Error fetching device health: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_device_health_api(self):
        """Fetch device health via API"""
        try:
            import requests
            
            headers = {
                'Authorization': f'Bearer {self.iot_api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.iot_endpoint}/devices/health",
                headers=headers,
                timeout=self.connection_timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                if not df.empty and 'last_communication' in df.columns:
                    df['last_communication'] = pd.to_datetime(df['last_communication'])
                return df
            else:
                print(f"Device health API returned status {response.status_code}")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error fetching device health from API: {str(e)}")
            return pd.DataFrame()
    
    def send_command(self, equipment_id, command, parameters=None):
        """Send command to IoT device"""
        try:
            if self.iot_endpoint and self.iot_api_key:
                return self._send_command_api(equipment_id, command, parameters)
            elif self.mqtt_broker:
                return self._send_command_mqtt(equipment_id, command, parameters)
            else:
                print("No IoT connection configured")
                return False
        except Exception as e:
            print(f"Error sending command: {str(e)}")
            return False
    
    def _send_command_api(self, equipment_id, command, parameters):
        """Send command via API"""
        try:
            import requests
            
            headers = {
                'Authorization': f'Bearer {self.iot_api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'command': command,
                'parameters': parameters or {}
            }
            
            response = requests.post(
                f"{self.iot_endpoint}/equipment/{equipment_id}/command",
                headers=headers,
                json=payload,
                timeout=self.connection_timeout
            )
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"Error sending command via API: {str(e)}")
            return False
    
    def _send_command_mqtt(self, equipment_id, command, parameters):
        """Send command via MQTT"""
        try:
            import paho.mqtt.client as mqtt
            
            client = mqtt.Client()
            client.connect(self.mqtt_broker, self.mqtt_port, 60)
            
            topic = f"factory/equipment/{equipment_id}/command"
            payload = json.dumps({
                'command': command,
                'parameters': parameters or {},
                'timestamp': datetime.now().isoformat()
            })
            
            result = client.publish(topic, payload)
            client.disconnect()
            
            return result.rc == 0
            
        except Exception as e:
            print(f"Error sending command via MQTT: {str(e)}")
            return False
    
    def get_connection_status(self):
        """Get detailed connection status information"""
        status = {
            'api_configured': bool(self.iot_endpoint and self.iot_api_key),
            'mqtt_configured': bool(self.mqtt_broker),
            'api_connected': False,
            'mqtt_connected': False,
            'last_check': datetime.now().isoformat()
        }
        
        if status['api_configured']:
            status['api_connected'] = self._test_api_connection()
        
        if status['mqtt_configured']:
            status['mqtt_connected'] = self._test_mqtt_connection()
        
        return status
