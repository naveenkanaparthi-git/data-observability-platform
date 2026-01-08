"""
SLA Monitoring

Monitors data freshness, completeness, latency, and availability.
"""

from datetime import datetime, timedelta
from typing import Dict, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import logging
from prometheus_client import Gauge, Counter
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus metrics
freshness_gauge = Gauge('data_freshness_minutes', 'Data freshness in minutes', ['table', 'source'])
completeness_gauge = Gauge('data_completeness_ratio', 'Data completeness ratio', ['table', 'source'])
latency_gauge = Gauge('pipeline_latency_minutes', 'Pipeline execution latency', ['pipeline'])
sla_violations_counter = Counter('sla_violations_total', 'Total SLA violations', ['sla_type', 'table'])


class SLAMonitor:
    """Monitors SLAs for data pipelines."""
    
    def __init__(self, db_config: Dict):
        self.db_config = db_config
        self.conn = None
        
    def connect(self):
        """Establish database connection."""
        self.conn = psycopg2.connect(
            host=self.db_config.get('host', 'localhost'),
            port=self.db_config.get('port', 5432),
            database=self.db_config.get('database', 'observability'),
            user=self.db_config.get('user', 'postgres'),
            password=self.db_config.get('password', 'postgres')
        )
        
    def check_freshness(self, table: str, timestamp_column: str, 
                       threshold_minutes: int = 60) -> Dict:
        """Check if data is fresh (updated within threshold)."""
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        
        query = f"""
        SELECT 
            MAX({timestamp_column}) as latest_timestamp,
            EXTRACT(EPOCH FROM (NOW() - MAX({timestamp_column}))) / 60 as age_minutes
        FROM {table}
        """
        
        cursor.execute(query)
        result = cursor.fetchone()
        
        if result and result['latest_timestamp']:
            age_minutes = result['age_minutes']
            is_fresh = age_minutes <= threshold_minutes
            
            # Update Prometheus metric
            freshness_gauge.labels(table=table, source='database').set(age_minutes)
            
            if not is_fresh:
                sla_violations_counter.labels(sla_type='freshness', table=table).inc()
            
            return {
                'table': table,
                'latest_timestamp': str(result['latest_timestamp']),
                'age_minutes': age_minutes,
                'threshold_minutes': threshold_minutes,
                'is_fresh': is_fresh,
                'violation': not is_fresh
            }
        else:
            return {
                'table': table,
                'error': 'No data found',
                'violation': True
            }
            
    def check_completeness(self, table: str, expected_min_rows: int = 1,
                          threshold: float = 0.95) -> Dict:
        """Check if table has expected completeness."""
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        
        # Get actual row count
        cursor.execute(f"SELECT COUNT(*) as row_count FROM {table}")
        result = cursor.fetchone()
        actual_rows = result['row_count'] if result else 0
        
        # Calculate completeness ratio
        completeness_ratio = min(actual_rows / expected_min_rows, 1.0) if expected_min_rows > 0 else 1.0
        is_complete = completeness_ratio >= threshold
        
        # Update Prometheus metric
        completeness_gauge.labels(table=table, source='database').set(completeness_ratio)
        
        if not is_complete:
            sla_violations_counter.labels(sla_type='completeness', table=table).inc()
        
        return {
            'table': table,
            'actual_rows': actual_rows,
            'expected_min_rows': expected_min_rows,
            'completeness_ratio': completeness_ratio,
            'threshold': threshold,
            'is_complete': is_complete,
            'violation': not is_complete
        }
        
    def check_latency(self, pipeline_name: str, execution_time: datetime,
                     threshold_minutes: int = 30) -> Dict:
        """Check pipeline execution latency."""
        latency_minutes = (datetime.utcnow() - execution_time).total_seconds() / 60
        is_within_sla = latency_minutes <= threshold_minutes
        
        # Update Prometheus metric
        latency_gauge.labels(pipeline=pipeline_name).set(latency_minutes)
        
        if not is_within_sla:
            sla_violations_counter.labels(sla_type='latency', table=pipeline_name).inc()
        
        return {
            'pipeline': pipeline_name,
            'execution_time': execution_time.isoformat(),
            'latency_minutes': latency_minutes,
            'threshold_minutes': threshold_minutes,
            'is_within_sla': is_within_sla,
            'violation': not is_within_sla
        }
        
    def check_availability(self, pipeline_name: str, success_rate: float,
                         threshold: float = 0.99) -> Dict:
        """Check pipeline availability (success rate)."""
        is_available = success_rate >= threshold
        
        if not is_available:
            sla_violations_counter.labels(sla_type='availability', table=pipeline_name).inc()
        
        return {
            'pipeline': pipeline_name,
            'success_rate': success_rate,
            'threshold': threshold,
            'is_available': is_available,
            'violation': not is_available
        }
        
    def monitor_all_slas(self, tables: List[str], pipelines: List[str]) -> Dict:
        """Monitor all SLAs for given tables and pipelines."""
        results = {
            'timestamp': datetime.utcnow().isoformat(),
            'freshness': {},
            'completeness': {},
            'latency': {},
            'availability': {},
            'violations': []
        }
        
        # Check freshness
        for table in tables:
            freshness_result = self.check_freshness(table, 'updated_at', threshold_minutes=60)
            results['freshness'][table] = freshness_result
            if freshness_result.get('violation'):
                results['violations'].append({
                    'type': 'freshness',
                    'table': table,
                    'details': freshness_result
                })
        
        # Check completeness
        for table in tables:
            completeness_result = self.check_completeness(table, expected_min_rows=1000)
            results['completeness'][table] = completeness_result
            if completeness_result.get('violation'):
                results['violations'].append({
                    'type': 'completeness',
                    'table': table,
                    'details': completeness_result
                })
        
        return results
        
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()


def main():
    """Example usage."""
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 5432)),
        'database': os.getenv('DB_NAME', 'observability'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'postgres')
    }
    
    monitor = SLAMonitor(db_config)
    
    try:
        monitor.connect()
        
        tables = ['orders', 'customers', 'products']
        pipelines = ['pipeline_1', 'pipeline_2']
        
        results = monitor.monitor_all_slas(tables, pipelines)
        
        import json
        print(json.dumps(results, indent=2))
        
    finally:
        monitor.close()


if __name__ == "__main__":
    main()
