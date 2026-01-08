# Setup Guide

## Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (via Docker)
- Prometheus & Grafana (via Docker)

## Step 1: Set up Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Step 2: Start Infrastructure

```bash
cd infrastructure
docker-compose up -d
```

This starts:
- PostgreSQL (metadata storage)
- Prometheus (metrics)
- Grafana (dashboards)

## Step 3: Initialize Great Expectations

```bash
great_expectations init
```

Follow the prompts to set up Great Expectations context.

## Step 4: Configure Application

1. **Copy configuration**:
   ```bash
   cp config/config.yaml.example config/config.yaml
   ```

2. **Update with your settings**:
   - Database credentials
   - Slack webhook (optional)
   - Email SMTP (optional)
   - PagerDuty key (optional)

## Step 5: Set up Database Schema

```bash
python -c "from metadata.lineage_tracker import LineageTracker; \
           tracker = LineageTracker({'host': 'localhost', 'port': 5432, \
           'database': 'observability', 'user': 'postgres', 'password': 'postgres'}); \
           tracker.connect()"
```

## Step 6: Run Observability Checks

```bash
# Check freshness
python monitoring/freshness_checker.py

# Monitor SLAs
python monitoring/sla_monitor.py

# Detect anomalies
python monitoring/anomaly_detector.py
```

## Step 7: Access Dashboards

- **Grafana**: http://localhost:3000
  - Username: admin
  - Password: admin

- **Prometheus**: http://localhost:9090

## Step 8: Test Alerting

```bash
python alerting/alert_manager.py
```

## Troubleshooting

### Database connection issues
- Verify PostgreSQL is running: `docker ps`
- Check connection credentials in config.yaml
- Verify port 5432 is accessible

### Great Expectations errors
- Ensure Great Expectations is initialized
- Check context root directory path
- Verify expectation suites exist

### Prometheus metrics not appearing
- Check Prometheus is running
- Verify metrics are being exported
- Check Prometheus configuration

## Next Steps

- Create custom expectation suites
- Set up additional data sources
- Configure alerting channels
- Build custom dashboards
- Integrate with existing pipelines
