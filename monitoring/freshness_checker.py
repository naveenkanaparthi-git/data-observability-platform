"""
Freshness Checker

Checks data freshness across multiple sources and tables.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FreshnessChecker:
    """Checks data freshness."""
    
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
        
    def check_table_freshness(self, table: str, timestamp_column: str,
                            expected_interval_minutes: int = 60) -> Dict:
        """Check freshness of a specific table."""
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        
        query = f"""
        SELECT 
            MAX({timestamp_column}) as latest_timestamp,
            COUNT(*) as row_count,
            EXTRACT(EPOCH FROM (NOW() - MAX({timestamp_column}))) / 60 as age_minutes
        FROM {table}
        """
        
        cursor.execute(query)
        result = cursor.fetchone()
        
        if result and result['latest_timestamp']:
            age_minutes = result['age_minutes']
            is_fresh = age_minutes <= expected_interval_minutes
            
            return {
                'table': table,
                'latest_timestamp': str(result['latest_timestamp']),
                'row_count': result['row_count'],
                'age_minutes': age_minutes,
                'expected_interval_minutes': expected_interval_minutes,
                'is_fresh': is_fresh,
                'status': 'fresh' if is_fresh else 'stale'
            }
        else:
            return {
                'table': table,
                'error': 'No data found',
                'status': 'error'
            }
            
    def check_all_tables(self, tables: List[Dict]) -> Dict:
        """Check freshness for multiple tables."""
        results = {
            'timestamp': datetime.utcnow().isoformat(),
            'tables': {},
            'summary': {
                'total_tables': len(tables),
                'fresh_count': 0,
                'stale_count': 0,
                'error_count': 0
            }
        }
        
        for table_config in tables:
            table_name = table_config['table']
            timestamp_col = table_config.get('timestamp_column', 'updated_at')
            interval = table_config.get('expected_interval_minutes', 60)
            
            result = self.check_table_freshness(table_name, timestamp_col, interval)
            results['tables'][table_name] = result
            
            if result.get('status') == 'fresh':
                results['summary']['fresh_count'] += 1
            elif result.get('status') == 'stale':
                results['summary']['stale_count'] += 1
            else:
                results['summary']['error_count'] += 1
        
        return results
        
    def check_pipeline_freshness(self, pipeline_name: str, 
                                 last_execution_time: datetime,
                                 expected_interval_minutes: int = 60) -> Dict:
        """Check freshness of a pipeline execution."""
        age_minutes = (datetime.utcnow() - last_execution_time).total_seconds() / 60
        is_fresh = age_minutes <= expected_interval_minutes
        
        return {
            'pipeline': pipeline_name,
            'last_execution_time': last_execution_time.isoformat(),
            'age_minutes': age_minutes,
            'expected_interval_minutes': expected_interval_minutes,
            'is_fresh': is_fresh,
            'status': 'fresh' if is_fresh else 'stale'
        }
        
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
    
    checker = FreshnessChecker(db_config)
    
    try:
        checker.connect()
        
        tables = [
            {'table': 'orders', 'timestamp_column': 'order_date', 'expected_interval_minutes': 60},
            {'table': 'customers', 'timestamp_column': 'updated_at', 'expected_interval_minutes': 120}
        ]
        
        results = checker.check_all_tables(tables)
        
        import json
        print(json.dumps(results, indent=2))
        
    finally:
        checker.close()


if __name__ == "__main__":
    main()
