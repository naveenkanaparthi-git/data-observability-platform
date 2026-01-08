"""
Alert Manager

Manages alerts and notifications for data quality issues.
"""

from typing import Dict, List, Optional
from datetime import datetime
import logging
from .notifiers import SlackNotifier, EmailNotifier, PagerDutyNotifier

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertManager:
    """Manages alerts and notifications."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.notifiers = []
        
        # Initialize notifiers
        if config.get('slack', {}).get('webhook_url'):
            self.notifiers.append(SlackNotifier(config['slack']))
            
        if config.get('email', {}).get('smtp_server'):
            self.notifiers.append(EmailNotifier(config['email']))
            
        if config.get('pagerduty', {}).get('integration_key'):
            self.notifiers.append(PagerDutyNotifier(config['pagerduty']))
            
        self.alert_history = []
        
    def send_alert(self, alert: Dict, severity: str = 'warning'):
        """Send alert through all configured channels."""
        alert_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'severity': severity,
            **alert
        }
        
        # Add to history
        self.alert_history.append(alert_data)
        
        # Send through all notifiers
        for notifier in self.notifiers:
            try:
                notifier.send(alert_data)
            except Exception as e:
                logger.error(f"Failed to send alert via {notifier.__class__.__name__}: {e}")
        
        logger.info(f"Alert sent: {alert.get('title', 'Unknown')}")
        
    def send_quality_alert(self, table: str, issue: str, details: Dict):
        """Send data quality alert."""
        alert = {
            'title': f'Data Quality Issue: {table}',
            'message': issue,
            'table': table,
            'details': details,
            'type': 'data_quality'
        }
        self.send_alert(alert, severity='error')
        
    def send_sla_violation_alert(self, sla_type: str, table: str, details: Dict):
        """Send SLA violation alert."""
        alert = {
            'title': f'SLA Violation: {sla_type} - {table}',
            'message': f'{sla_type} SLA violated for {table}',
            'sla_type': sla_type,
            'table': table,
            'details': details,
            'type': 'sla_violation'
        }
        self.send_alert(alert, severity='critical')
        
    def send_anomaly_alert(self, anomaly_type: str, details: Dict):
        """Send anomaly detection alert."""
        alert = {
            'title': f'Anomaly Detected: {anomaly_type}',
            'message': f'Anomaly detected: {anomaly_type}',
            'anomaly_type': anomaly_type,
            'details': details,
            'type': 'anomaly'
        }
        self.send_alert(alert, severity='warning')
        
    def get_alert_history(self, limit: int = 100) -> List[Dict]:
        """Get recent alert history."""
        return self.alert_history[-limit:]


def main():
    """Example usage."""
    config = {
        'slack': {
            'webhook_url': os.getenv('SLACK_WEBHOOK_URL')
        },
        'email': {
            'smtp_server': os.getenv('SMTP_SERVER'),
            'from_email': os.getenv('FROM_EMAIL'),
            'to_emails': [os.getenv('TO_EMAIL')]
        }
    }
    
    manager = AlertManager(config)
    
    # Send quality alert
    manager.send_quality_alert(
        table='orders',
        issue='High null percentage detected',
        details={'null_percentage': 0.15, 'threshold': 0.1}
    )
    
    # Send SLA violation
    manager.send_sla_violation_alert(
        sla_type='freshness',
        table='orders',
        details={'age_minutes': 120, 'threshold_minutes': 60}
    )


if __name__ == "__main__":
    main()
