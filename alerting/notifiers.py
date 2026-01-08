"""
Alert Notifiers

Sends alerts through various channels (Slack, Email, PagerDuty).
"""

import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SlackNotifier:
    """Sends alerts to Slack."""
    
    def __init__(self, config: Dict):
        self.webhook_url = config.get('webhook_url')
        
    def send(self, alert: Dict):
        """Send alert to Slack."""
        if not self.webhook_url:
            logger.warning("Slack webhook URL not configured")
            return
            
        message = self._format_message(alert)
        
        payload = {
            'text': alert.get('title', 'Alert'),
            'blocks': [
                {
                    'type': 'section',
                    'text': {
                        'type': 'mrkdwn',
                        'text': message
                    }
                }
            ]
        }
        
        try:
            response = requests.post(self.webhook_url, json=payload)
            response.raise_for_status()
            logger.info("Slack alert sent successfully")
        except Exception as e:
            logger.error(f"Failed to send Slack alert: {e}")
            
    def _format_message(self, alert: Dict) -> str:
        """Format alert message for Slack."""
        severity_emoji = {
            'critical': '🔴',
            'error': '🟠',
            'warning': '🟡',
            'info': '🔵'
        }
        
        emoji = severity_emoji.get(alert.get('severity', 'info'), '⚪')
        
        message = f"{emoji} *{alert.get('title', 'Alert')}*\n\n"
        message += f"*Message:* {alert.get('message', 'No message')}\n"
        message += f"*Timestamp:* {alert.get('timestamp', 'Unknown')}\n"
        
        if 'details' in alert:
            message += f"\n*Details:*\n```{alert['details']}```"
            
        return message


class EmailNotifier:
    """Sends alerts via email."""
    
    def __init__(self, config: Dict):
        self.smtp_server = config.get('smtp_server')
        self.smtp_port = config.get('smtp_port', 587)
        self.from_email = config.get('from_email')
        self.to_emails = config.get('to_emails', [])
        self.username = config.get('username')
        self.password = config.get('password')
        
    def send(self, alert: Dict):
        """Send alert via email."""
        if not self.smtp_server or not self.from_email:
            logger.warning("Email configuration incomplete")
            return
            
        msg = MIMEMultipart()
        msg['From'] = self.from_email
        msg['To'] = ', '.join(self.to_emails)
        msg['Subject'] = alert.get('title', 'Data Observability Alert')
        
        body = self._format_message(alert)
        msg.attach(MIMEText(body, 'plain'))
        
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            if self.username and self.password:
                server.login(self.username, self.password)
            server.send_message(msg)
            server.quit()
            logger.info("Email alert sent successfully")
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            
    def _format_message(self, alert: Dict) -> str:
        """Format alert message for email."""
        message = f"Alert: {alert.get('title', 'Unknown')}\n\n"
        message += f"Severity: {alert.get('severity', 'unknown')}\n"
        message += f"Message: {alert.get('message', 'No message')}\n"
        message += f"Timestamp: {alert.get('timestamp', 'Unknown')}\n\n"
        
        if 'details' in alert:
            import json
            message += f"Details:\n{json.dumps(alert['details'], indent=2)}\n"
            
        return message


class PagerDutyNotifier:
    """Sends alerts to PagerDuty."""
    
    def __init__(self, config: Dict):
        self.integration_key = config.get('integration_key')
        self.api_url = "https://events.pagerduty.com/v2/enqueue"
        
    def send(self, alert: Dict):
        """Send alert to PagerDuty."""
        if not self.integration_key:
            logger.warning("PagerDuty integration key not configured")
            return
            
        severity_map = {
            'critical': 'critical',
            'error': 'error',
            'warning': 'warning',
            'info': 'info'
        }
        
        payload = {
            'routing_key': self.integration_key,
            'event_action': 'trigger',
            'payload': {
                'summary': alert.get('title', 'Data Observability Alert'),
                'severity': severity_map.get(alert.get('severity', 'info'), 'info'),
                'source': alert.get('table', 'data-platform'),
                'custom_details': alert.get('details', {})
            }
        }
        
        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            logger.info("PagerDuty alert sent successfully")
        except Exception as e:
            logger.error(f"Failed to send PagerDuty alert: {e}")
