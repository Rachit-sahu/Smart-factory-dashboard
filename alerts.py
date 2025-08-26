from datetime import datetime, timedelta
import numpy as np

class AlertSystem:
    """Manages alerts and notifications for the smart factory dashboard"""
    
    def __init__(self):
        self.alert_history = []
        self.severity_levels = ['Low', 'Medium', 'High', 'Critical']
    
    def check_alerts(self, production_data, iot_data, thresholds):
        """Check for various alert conditions"""
        alerts = []
        current_time = datetime.now()
        
        # Check production alerts
        alerts.extend(self._check_production_alerts(production_data, thresholds, current_time))
        
        # Check IoT device alerts
        alerts.extend(self._check_iot_alerts(iot_data, current_time))
        
        # Store alerts in history
        self.alert_history.extend(alerts)
        
        # Keep only recent alerts (last 24 hours)
        cutoff_time = current_time - timedelta(hours=24)
        self.alert_history = [
            alert for alert in self.alert_history 
            if alert['timestamp_obj'] > cutoff_time
        ]
        
        return alerts
    
    def _check_production_alerts(self, production_data, thresholds, current_time):
        """Check for production-related alerts"""
        alerts = []
        
        for line_data in production_data:
            line_name = line_data['production_line']
            
            # OEE threshold alert
            if line_data['oee'] < thresholds['oee']:
                severity = self._determine_severity(line_data['oee'], thresholds['oee'], 'below')
                alerts.append({
                    'type': 'OEE_LOW',
                    'severity': severity,
                    'message': f"OEE below threshold on {line_name}: {line_data['oee']:.1f}% (Target: {thresholds['oee']}%)",
                    'production_line': line_name,
                    'value': line_data['oee'],
                    'threshold': thresholds['oee'],
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Availability threshold alert
            if line_data['availability'] < thresholds['availability']:
                severity = self._determine_severity(line_data['availability'], thresholds['availability'], 'below')
                alerts.append({
                    'type': 'AVAILABILITY_LOW',
                    'severity': severity,
                    'message': f"Low availability on {line_name}: {line_data['availability']:.1f}% (Target: {thresholds['availability']}%)",
                    'production_line': line_name,
                    'value': line_data['availability'],
                    'threshold': thresholds['availability'],
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Quality threshold alert
            if line_data['quality'] < thresholds['quality']:
                severity = self._determine_severity(line_data['quality'], thresholds['quality'], 'below')
                alerts.append({
                    'type': 'QUALITY_LOW',
                    'severity': severity,
                    'message': f"Quality issues on {line_name}: {line_data['quality']:.1f}% (Target: {thresholds['quality']}%)",
                    'production_line': line_name,
                    'value': line_data['quality'],
                    'threshold': thresholds['quality'],
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # High downtime alert
            if line_data['downtime_minutes'] > 20:
                severity = 'High' if line_data['downtime_minutes'] > 30 else 'Medium'
                alerts.append({
                    'type': 'HIGH_DOWNTIME',
                    'severity': severity,
                    'message': f"Extended downtime on {line_name}: {line_data['downtime_minutes']} minutes",
                    'production_line': line_name,
                    'value': line_data['downtime_minutes'],
                    'threshold': 20,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # High defect count alert
            if line_data['defect_count'] > 10:
                severity = 'High' if line_data['defect_count'] > 15 else 'Medium'
                alerts.append({
                    'type': 'HIGH_DEFECTS',
                    'severity': severity,
                    'message': f"High defect count on {line_name}: {line_data['defect_count']} defects",
                    'production_line': line_name,
                    'value': line_data['defect_count'],
                    'threshold': 10,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Temperature alerts
            if line_data.get('temperature', 65) > 75:
                severity = 'Critical' if line_data['temperature'] > 80 else 'High'
                alerts.append({
                    'type': 'HIGH_TEMPERATURE',
                    'severity': severity,
                    'message': f"High temperature on {line_name}: {line_data['temperature']:.1f}°C",
                    'production_line': line_name,
                    'value': line_data['temperature'],
                    'threshold': 75,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Energy consumption alerts
            if line_data.get('energy_consumption', 150) > 200:
                severity = 'Medium'
                alerts.append({
                    'type': 'HIGH_ENERGY',
                    'severity': severity,
                    'message': f"High energy consumption on {line_name}: {line_data['energy_consumption']:.1f} kW",
                    'production_line': line_name,
                    'value': line_data['energy_consumption'],
                    'threshold': 200,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
        
        return alerts
    
    def _check_iot_alerts(self, iot_data, current_time):
        """Check for IoT device-related alerts"""
        alerts = []
        
        for device in iot_data:
            device_id = device['device_id']
            location = device['location']
            
            # Device offline alert
            if device['status'] == 'Offline':
                alerts.append({
                    'type': 'DEVICE_OFFLINE',
                    'severity': 'Critical',
                    'message': f"Device {device_id} is offline at {location}",
                    'device_id': device_id,
                    'location': location,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Device warning alert
            elif device['status'] == 'Warning':
                alerts.append({
                    'type': 'DEVICE_WARNING',
                    'severity': 'Medium',
                    'message': f"Device {device_id} showing warning status at {location}",
                    'device_id': device_id,
                    'location': location,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Low health score alert
            if device['health_score'] < 70:
                severity = 'Critical' if device['health_score'] < 50 else 'High'
                alerts.append({
                    'type': 'LOW_HEALTH',
                    'severity': severity,
                    'message': f"Low health score for {device_id}: {device['health_score']:.1f}%",
                    'device_id': device_id,
                    'location': location,
                    'value': device['health_score'],
                    'threshold': 70,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Low battery alert (for battery-powered devices)
            if device.get('battery_level') and device['battery_level'] < 20:
                severity = 'Critical' if device['battery_level'] < 10 else 'High'
                alerts.append({
                    'type': 'LOW_BATTERY',
                    'severity': severity,
                    'message': f"Low battery for {device_id}: {device['battery_level']}%",
                    'device_id': device_id,
                    'location': location,
                    'value': device['battery_level'],
                    'threshold': 20,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Poor signal strength alert
            if device['signal_strength'] < -70:
                severity = 'Medium'
                alerts.append({
                    'type': 'WEAK_SIGNAL',
                    'severity': severity,
                    'message': f"Weak signal for {device_id}: {device['signal_strength']} dBm",
                    'device_id': device_id,
                    'location': location,
                    'value': device['signal_strength'],
                    'threshold': -70,
                    'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                    'timestamp_obj': current_time
                })
            
            # Sensor reading alerts
            if device.get('reading'):
                if device['device_type'] == 'Temperature Sensor' and device['reading'] > 75:
                    severity = 'Critical' if device['reading'] > 80 else 'High'
                    alerts.append({
                        'type': 'SENSOR_HIGH_TEMP',
                        'severity': severity,
                        'message': f"High temperature reading from {device_id}: {device['reading']}°C",
                        'device_id': device_id,
                        'location': location,
                        'value': device['reading'],
                        'threshold': 75,
                        'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                        'timestamp_obj': current_time
                    })
                
                elif device['device_type'] == 'Pressure Sensor' and (device['reading'] > 3.0 or device['reading'] < 2.0):
                    severity = 'High'
                    alerts.append({
                        'type': 'SENSOR_PRESSURE_ANOMALY',
                        'severity': severity,
                        'message': f"Abnormal pressure reading from {device_id}: {device['reading']} bar",
                        'device_id': device_id,
                        'location': location,
                        'value': device['reading'],
                        'threshold': '2.0-3.0',
                        'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                        'timestamp_obj': current_time
                    })
                
                elif device['device_type'] == 'Vibration Sensor' and device['reading'] > 1.0:
                    severity = 'High'
                    alerts.append({
                        'type': 'SENSOR_HIGH_VIBRATION',
                        'severity': severity,
                        'message': f"High vibration reading from {device_id}: {device['reading']} mm/s",
                        'device_id': device_id,
                        'location': location,
                        'value': device['reading'],
                        'threshold': 1.0,
                        'timestamp': current_time.strftime("%Y-%m-%d %H:%M:%S"),
                        'timestamp_obj': current_time
                    })
        
        return alerts
    
    def _determine_severity(self, value, threshold, comparison_type):
        """Determine alert severity based on how far the value deviates from threshold"""
        if comparison_type == 'below':
            deviation_percent = ((threshold - value) / threshold) * 100
        else:  # above
            deviation_percent = ((value - threshold) / threshold) * 100
        
        if deviation_percent > 30:
            return 'Critical'
        elif deviation_percent > 20:
            return 'High'
        elif deviation_percent > 10:
            return 'Medium'
        else:
            return 'Low'
    
    def get_alert_summary(self):
        """Get summary of recent alerts"""
        if not self.alert_history:
            return {'total': 0, 'by_severity': {}, 'by_type': {}}
        
        recent_alerts = [
            alert for alert in self.alert_history
            if alert['timestamp_obj'] > datetime.now() - timedelta(hours=1)
        ]
        
        severity_counts = {}
        type_counts = {}
        
        for alert in recent_alerts:
            severity = alert['severity']
            alert_type = alert['type']
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            type_counts[alert_type] = type_counts.get(alert_type, 0) + 1
        
        return {
            'total': len(recent_alerts),
            'by_severity': severity_counts,
            'by_type': type_counts
        }
    
    def clear_alerts(self):
        """Clear alert history"""
        self.alert_history = []
