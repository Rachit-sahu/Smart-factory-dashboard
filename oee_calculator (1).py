import numpy as np
from datetime import datetime, timedelta

class OEECalculator:
    """Calculates OEE (Overall Equipment Effectiveness) metrics"""
    
    def __init__(self):
        pass
    
    def calculate_oee_metrics(self, production_data):
        """Calculate overall OEE metrics from production data"""
        if not production_data:
            return {
                'overall_oee': 0,
                'availability': 0,
                'performance': 0,
                'quality': 0,
                'oee_trend': 0,
                'availability_trend': 0,
                'performance_trend': 0,
                'quality_trend': 0
            }
        
        # Calculate weighted averages based on target production
        total_target = sum(line['target_production'] for line in production_data)
        
        if total_target == 0:
            weights = [1/len(production_data)] * len(production_data)
        else:
            weights = [line['target_production'] / total_target for line in production_data]
        
        overall_availability = sum(line['availability'] * weight for line, weight in zip(production_data, weights))
        overall_performance = sum(line['performance'] * weight for line, weight in zip(production_data, weights))
        overall_quality = sum(line['quality'] * weight for line, weight in zip(production_data, weights))
        
        overall_oee = (overall_availability * overall_performance * overall_quality) / 10000
        
        # Calculate trends (simulated for demo)
        oee_trend = np.random.uniform(-2, 3)
        availability_trend = np.random.uniform(-1, 2)
        performance_trend = np.random.uniform(-2, 2)
        quality_trend = np.random.uniform(-0.5, 1)
        
        return {
            'overall_oee': overall_oee,
            'availability': overall_availability,
            'performance': overall_performance,
            'quality': overall_quality,
            'oee_trend': oee_trend,
            'availability_trend': availability_trend,
            'performance_trend': performance_trend,
            'quality_trend': quality_trend
        }
    
    def calculate_line_oee(self, availability, performance, quality):
        """Calculate OEE for a single production line"""
        return (availability * performance * quality) / 10000
    
    def analyze_downtime(self, historical_data):
        """Analyze downtime patterns from historical data"""
        if not historical_data:
            return []
        
        downtime_events = []
        
        # Group by production line
        lines = {}
        for record in historical_data:
            line = record['production_line']
            if line not in lines:
                lines[line] = []
            lines[line].append(record)
        
        # Analyze each line for significant downtime
        for line, records in lines.items():
            records.sort(key=lambda x: x['timestamp'])
            
            for i, record in enumerate(records):
                if record.get('downtime', 0) > 10:  # Significant downtime threshold
                    # Simulate downtime reasons
                    reasons = [
                        "Equipment Maintenance",
                        "Material Shortage",
                        "Quality Issues",
                        "Setup/Changeover",
                        "Equipment Failure",
                        "Operator Break"
                    ]
                    
                    downtime_events.append({
                        'production_line': line,
                        'timestamp': record['timestamp'],
                        'duration_minutes': record['downtime'],
                        'reason': np.random.choice(reasons),
                        'impact_on_oee': round(record['downtime'] * 0.1, 1),
                        'resolved': True
                    })
        
        return downtime_events
    
    def calculate_performance_efficiency(self, actual_production, target_production, actual_time, ideal_time):
        """Calculate performance efficiency"""
        if target_production == 0 or actual_time == 0:
            return 0
        
        ideal_cycle_time = ideal_time / target_production if target_production > 0 else 0
        actual_cycle_time = actual_time / actual_production if actual_production > 0 else float('inf')
        
        if actual_cycle_time == 0:
            return 100
        
        performance = (ideal_cycle_time / actual_cycle_time) * 100
        return min(100, max(0, performance))
    
    def calculate_availability(self, planned_time, downtime):
        """Calculate availability percentage"""
        if planned_time <= 0:
            return 0
        
        operating_time = planned_time - downtime
        return (operating_time / planned_time) * 100
    
    def calculate_quality_rate(self, total_production, defective_units):
        """Calculate quality rate percentage"""
        if total_production <= 0:
            return 0
        
        good_units = total_production - defective_units
        return (good_units / total_production) * 100
