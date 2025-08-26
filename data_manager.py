import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json

class DataManager:
    """Manages data connections and retrieval for the smart factory dashboard"""
    
    def __init__(self):
        self.api_key = os.getenv("FACTORY_API_KEY", "")
        self.database_url = os.getenv("DATABASE_URL", "")
        self.data_source = os.getenv("DATA_SOURCE", "api")  # api, database, or file
        
    def get_current_production_data(self):
        """Get current production data from configured source"""
        try:
            if self.data_source == "api" and self.api_key:
                return self._fetch_from_api()
            elif self.data_source == "database" and self.database_url:
                return self._fetch_from_database()
            else:
                # Return empty DataFrame with proper structure when no data source is configured
                return pd.DataFrame(columns=[
                    'timestamp', 'production_rate', 'target_rate', 'actual_output',
                    'planned_output', 'good_parts', 'total_parts', 'downtime_minutes',
                    'planned_runtime_minutes'
                ])
        except Exception as e:
            print(f"Error fetching production data: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_from_api(self):
        """Fetch production data from API"""
        # This would implement actual API calls to factory systems
        # For now, return empty DataFrame since we don't have mock data
        import requests
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            api_url = os.getenv("PRODUCTION_API_URL", "")
            if not api_url:
                return pd.DataFrame()
                
            response = requests.get(f"{api_url}/production/current", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return pd.DataFrame(data)
            else:
                print(f"API request failed with status {response.status_code}")
                return pd.DataFrame()
                
        except requests.exceptions.RequestException as e:
            print(f"API connection error: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_from_database(self):
        """Fetch production data from database"""
        # This would implement actual database connections
        # For now, return empty DataFrame since we don't have mock data
        try:
            import psycopg2
            import sqlalchemy
            
            engine = sqlalchemy.create_engine(self.database_url)
            
            query = """
            SELECT 
                timestamp,
                production_rate,
                target_rate,
                actual_output,
                planned_output,
                good_parts,
                total_parts,
                downtime_minutes,
                planned_runtime_minutes
            FROM production_metrics 
            WHERE timestamp >= NOW() - INTERVAL '1 hour'
            ORDER BY timestamp DESC
            LIMIT 1000
            """
            
            return pd.read_sql(query, engine)
            
        except Exception as e:
            print(f"Database connection error: {str(e)}")
            return pd.DataFrame()
    
    def get_hourly_production_data(self):
        """Get hourly production data for trends"""
        try:
            if self.data_source == "api" and self.api_key:
                return self._fetch_hourly_from_api()
            elif self.data_source == "database" and self.database_url:
                return self._fetch_hourly_from_database()
            else:
                return pd.DataFrame(columns=['timestamp', 'production_rate', 'target_rate'])
        except Exception as e:
            print(f"Error fetching hourly data: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_hourly_from_api(self):
        """Fetch hourly data from API"""
        import requests
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            api_url = os.getenv("PRODUCTION_API_URL", "")
            if not api_url:
                return pd.DataFrame()
                
            # Get last 24 hours of data
            end_time = datetime.now()
            start_time = end_time - timedelta(hours=24)
            
            params = {
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'interval': 'hourly'
            }
            
            response = requests.get(f"{api_url}/production/hourly", headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                if not df.empty:
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error fetching hourly API data: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_hourly_from_database(self):
        """Fetch hourly data from database"""
        try:
            import sqlalchemy
            
            engine = sqlalchemy.create_engine(self.database_url)
            
            query = """
            SELECT 
                DATE_TRUNC('hour', timestamp) as timestamp,
                AVG(production_rate) as production_rate,
                AVG(target_rate) as target_rate,
                SUM(actual_output) as total_output
            FROM production_metrics 
            WHERE timestamp >= NOW() - INTERVAL '24 hours'
            GROUP BY DATE_TRUNC('hour', timestamp)
            ORDER BY timestamp DESC
            """
            
            df = pd.read_sql(query, engine)
            if not df.empty:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
            
        except Exception as e:
            print(f"Error fetching hourly database data: {str(e)}")
            return pd.DataFrame()
    
    def get_current_alerts(self):
        """Get current production alerts"""
        try:
            if self.data_source == "api" and self.api_key:
                return self._fetch_alerts_from_api()
            elif self.data_source == "database" and self.database_url:
                return self._fetch_alerts_from_database()
            else:
                return pd.DataFrame(columns=['equipment_id', 'message', 'severity', 'timestamp'])
        except Exception as e:
            print(f"Error fetching alerts: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_alerts_from_api(self):
        """Fetch alerts from API"""
        import requests
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            api_url = os.getenv("PRODUCTION_API_URL", "")
            if not api_url:
                return pd.DataFrame()
                
            response = requests.get(f"{api_url}/alerts/active", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                df = pd.DataFrame(data)
                if not df.empty:
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error fetching alerts from API: {str(e)}")
            return pd.DataFrame()
    
    def _fetch_alerts_from_database(self):
        """Fetch alerts from database"""
        try:
            import sqlalchemy
            
            engine = sqlalchemy.create_engine(self.database_url)
            
            query = """
            SELECT 
                equipment_id,
                message,
                severity,
                timestamp
            FROM alerts 
            WHERE status = 'active'
            ORDER BY timestamp DESC
            LIMIT 50
            """
            
            df = pd.read_sql(query, engine)
            if not df.empty:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
            
        except Exception as e:
            print(f"Error fetching alerts from database: {str(e)}")
            return pd.DataFrame()
    
    def save_configuration(self, config):
        """Save dashboard configuration"""
        try:
            with open('config.json', 'w') as f:
                json.dump(config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving configuration: {str(e)}")
            return False
    
    def load_configuration(self):
        """Load dashboard configuration"""
        try:
            if os.path.exists('config.json'):
                with open('config.json', 'r') as f:
                    return json.load(f)
            else:
                return {
                    'oee_target': 75.0,
                    'availability_target': 85.0,
                    'performance_target': 90.0,
                    'quality_target': 95.0,
                    'alert_thresholds': {
                        'low_oee': 60.0,
                        'high_downtime': 30,
                        'low_quality': 90.0
                    }
                }
        except Exception as e:
            print(f"Error loading configuration: {str(e)}")
            return {}
