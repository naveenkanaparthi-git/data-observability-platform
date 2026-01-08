"""
Lineage Tracker

Tracks data lineage across pipelines and systems.
"""

from typing import Dict, List, Optional
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LineageTracker:
    """Tracks data lineage."""
    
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
        self._create_tables()
        
    def _create_tables(self):
        """Create lineage tracking tables."""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lineage_nodes (
                id SERIAL PRIMARY KEY,
                node_id VARCHAR(255) UNIQUE NOT NULL,
                node_type VARCHAR(50) NOT NULL,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                metadata JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lineage_edges (
                id SERIAL PRIMARY KEY,
                source_node_id VARCHAR(255) NOT NULL,
                target_node_id VARCHAR(255) NOT NULL,
                edge_type VARCHAR(50) NOT NULL,
                transformation JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (source_node_id) REFERENCES lineage_nodes(node_id),
                FOREIGN KEY (target_node_id) REFERENCES lineage_nodes(node_id)
            )
        """)
        
        self.conn.commit()
        
    def register_node(self, node_id: str, node_type: str, name: str,
                     description: Optional[str] = None, metadata: Optional[Dict] = None):
        """Register a lineage node."""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO lineage_nodes (node_id, node_type, name, description, metadata)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (node_id) DO UPDATE SET
                name = EXCLUDED.name,
                description = EXCLUDED.description,
                metadata = EXCLUDED.metadata
        """, (node_id, node_type, name, description, json.dumps(metadata) if metadata else None))
        
        self.conn.commit()
        logger.info(f"Registered node: {node_id}")
        
    def register_edge(self, source_node_id: str, target_node_id: str,
                     edge_type: str = 'transforms', transformation: Optional[Dict] = None):
        """Register a lineage edge."""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO lineage_edges (source_node_id, target_node_id, edge_type, transformation)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT DO NOTHING
        """, (source_node_id, target_node_id, edge_type, 
              json.dumps(transformation) if transformation else None))
        
        self.conn.commit()
        logger.info(f"Registered edge: {source_node_id} -> {target_node_id}")
        
    def get_upstream_lineage(self, node_id: str, depth: int = 10) -> List[Dict]:
        """Get upstream lineage for a node."""
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        
        # Recursive query to get upstream nodes
        query = """
            WITH RECURSIVE upstream AS (
                SELECT source_node_id, target_node_id, 1 as depth
                FROM lineage_edges
                WHERE target_node_id = %s
                
                UNION ALL
                
                SELECT e.source_node_id, e.target_node_id, u.depth + 1
                FROM lineage_edges e
                INNER JOIN upstream u ON e.target_node_id = u.source_node_id
                WHERE u.depth < %s
            )
            SELECT DISTINCT n.*
            FROM upstream u
            JOIN lineage_nodes n ON n.node_id = u.source_node_id
            ORDER BY u.depth
        """
        
        cursor.execute(query, (node_id, depth))
        return [dict(row) for row in cursor.fetchall()]
        
    def get_downstream_lineage(self, node_id: str, depth: int = 10) -> List[Dict]:
        """Get downstream lineage for a node."""
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        
        query = """
            WITH RECURSIVE downstream AS (
                SELECT source_node_id, target_node_id, 1 as depth
                FROM lineage_edges
                WHERE source_node_id = %s
                
                UNION ALL
                
                SELECT e.source_node_id, e.target_node_id, d.depth + 1
                FROM lineage_edges e
                INNER JOIN downstream d ON e.source_node_id = d.target_node_id
                WHERE d.depth < %s
            )
            SELECT DISTINCT n.*
            FROM downstream d
            JOIN lineage_nodes n ON n.node_id = d.target_node_id
            ORDER BY d.depth
        """
        
        cursor.execute(query, (node_id, depth))
        return [dict(row) for row in cursor.fetchall()]
        
    def get_full_lineage(self, node_id: str) -> Dict:
        """Get full lineage (upstream and downstream) for a node."""
        return {
            'node_id': node_id,
            'upstream': self.get_upstream_lineage(node_id),
            'downstream': self.get_downstream_lineage(node_id)
        }
        
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()


def main():
    """Example usage."""
    db_config = {
        'host': 'localhost',
        'port': 5432,
        'database': 'observability',
        'user': 'postgres',
        'password': 'postgres'
    }
    
    tracker = LineageTracker(db_config)
    
    try:
        tracker.connect()
        
        # Register nodes
        tracker.register_node('source_1', 'table', 'Orders Table', 
                            metadata={'schema': 'public', 'database': 'analytics'})
        tracker.register_node('pipeline_1', 'pipeline', 'ETL Pipeline',
                            metadata={'type': 'spark', 'schedule': 'daily'})
        tracker.register_node('target_1', 'table', 'Orders Mart',
                            metadata={'schema': 'marts', 'database': 'analytics'})
        
        # Register edges
        tracker.register_edge('source_1', 'pipeline_1', 'reads_from')
        tracker.register_edge('pipeline_1', 'target_1', 'writes_to')
        
        # Get lineage
        lineage = tracker.get_full_lineage('target_1')
        import json
        print(json.dumps(lineage, indent=2, default=str))
        
    finally:
        tracker.close()


if __name__ == "__main__":
    main()
