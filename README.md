# Data Observability & Quality Platform

A production-grade data observability platform focused on data quality, monitoring, metadata management, and reliability engineering for modern data pipelines.

## Problem Statement

Data teams need comprehensive observability into their data pipelines to ensure reliability, quality, and trust. This project demonstrates a complete observability platform that:

- Monitors data quality with automated checks
- Tracks data lineage and metadata
- Enforces SLAs and freshness requirements
- Detects anomalies and data drift
- Provides real-time alerts and dashboards
- Implements data profiling and validation

**Business Context**: A data engineering team needs to ensure data reliability across multiple pipelines. The system must detect quality issues early, track data lineage for compliance, monitor SLAs, and provide visibility into data health across the organization.

## Architecture

```
┌─────────────────┐
│  Data Sources   │
│  - Pipelines    │──┐
│  - Tables       │  │
│  - APIs         │  │
└─────────────────┘  │
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
┌──────────────────┐  ┌──────────────────────┐
│  Great          │  │  Metadata Collector   │
│  Expectations   │  │  (Lineage, Schema)   │
│  (Quality)      │  │                       │
└──────────────────┘  └──────────────────────┘
         │                       │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  Observability Engine │
         │  - Profiling          │
         │  - Anomaly Detection  │
         │  - SLA Monitoring     │
         └───────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
┌──────────────────┐  ┌──────────────────────┐
│  Alerting       │  │  Metrics Store       │
│  System         │  │  (Time Series DB)    │
└──────────────────┘  └──────────────────────┘
         │                       │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  Dashboard &          │
         │  Reporting            │
         └───────────────────────┘
```

## Technology Stack

- **Data Quality**: Great Expectations
- **Metadata**: OpenLineage, DataHub (or custom)
- **Monitoring**: Prometheus, Grafana
- **Alerting**: PagerDuty, Slack, Email
- **Storage**: PostgreSQL, TimescaleDB
- **Orchestration**: Dagster (for observability jobs)
- **Languages**: Python 3.11+
- **Infrastructure**: Docker, Kubernetes (optional)

## What I Built

### 1. Great Expectations Integration
- Automated data quality checks
- Expectation suites for common patterns
- Validation results storage
- Custom expectations

### 2. Metadata Management
- Schema tracking and evolution
- Data lineage capture
- Column-level metadata
- Table relationships

### 3. SLA Monitoring
- Freshness checks (data arrival time)
- Completeness checks (record counts)
- Latency monitoring (pipeline execution)
- Availability tracking

### 4. Anomaly Detection
- Statistical anomaly detection
- Data drift detection
- Volume anomaly detection
- Schema change detection

### 5. Data Profiling
- Automatic profiling on ingestion
- Statistical summaries
- Distribution analysis
- Correlation detection

### 6. Alerting System
- Multi-channel alerts (Slack, Email, PagerDuty)
- Alert routing and escalation
- Alert suppression and deduplication
- On-call integration

### 7. Observability Dashboard
- Data quality metrics
- Pipeline health status
- SLA compliance tracking
- Anomaly visualization

### 8. Lineage Tracking
- Automatic lineage capture
- Cross-system lineage
- Impact analysis
- Change propagation tracking

## Key Skills Demonstrated

- **Data Quality Engineering**: Great Expectations, validation frameworks
- **Observability**: Monitoring, alerting, dashboards
- **Metadata Management**: Schema tracking, lineage
- **SLA Management**: Freshness, completeness, latency
- **Anomaly Detection**: Statistical methods, drift detection
- **Reliability Engineering**: Error handling, alerting, on-call
- **Data Profiling**: Statistical analysis, distribution analysis

## Repository Structure

```
data-observability-platform/
├── README.md
├── architecture/
│   └── diagram.md
├── quality/
│   ├── great_expectations/
│   ├── expectations/
│   └── validators.py
├── metadata/
│   ├── lineage_tracker.py
│   ├── schema_registry.py
│   └── metadata_collector.py
├── monitoring/
│   ├── sla_monitor.py
│   ├── freshness_checker.py
│   └── anomaly_detector.py
├── alerting/
│   ├── alert_manager.py
│   ├── notifiers.py
│   └── escalation.py
├── dashboard/
│   ├── api/
│   ├── frontend/
│   └── metrics.py
├── infrastructure/
│   ├── docker-compose.yml
│   └── kubernetes/
├── ci/
│   └── .github/
│       └── workflows/
│           └── pipeline.yml
├── config/
│   └── config.yaml.example
└── docs/
    ├── setup.md
    └── architecture.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (for metadata storage)
- Prometheus & Grafana (for metrics)

### Quick Start

1. **Set up environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Start infrastructure**:
   ```bash
   docker-compose up -d
   ```

3. **Initialize Great Expectations**:
   ```bash
   great_expectations init
   ```

4. **Run observability checks**:
   ```bash
   python monitoring/sla_monitor.py
   python quality/validators.py
   ```

## Configuration

Copy `config/config.yaml.example` to `config/config.yaml`:

```yaml
observability:
  metadata_db:
    host: localhost
    port: 5432
    database: observability
    user: postgres
    password: postgres
  
  great_expectations:
    context_root_dir: ./great_expectations
    
  monitoring:
    prometheus_url: http://localhost:9090
    metrics_retention_days: 90
    
  alerting:
    slack_webhook: your-slack-webhook
    email_smtp: smtp.example.com
    pagerduty_key: your-pagerduty-key
    
  sla:
    freshness_threshold_minutes: 60
    completeness_threshold: 0.95
    latency_threshold_minutes: 30
```

## Data Flow

1. **Collection**: Metadata and metrics collected from pipelines
2. **Validation**: Great Expectations checks data quality
3. **Analysis**: Profiling and anomaly detection
4. **Monitoring**: SLA and freshness checks
5. **Alerting**: Notifications on violations
6. **Visualization**: Dashboard and reports

## Portfolio Summary

**Problem**: Build a comprehensive data observability platform for monitoring data quality, tracking lineage, and ensuring reliability.

**Architecture**: Data Sources → Quality Checks → Metadata Tracking → Monitoring → Alerting → Dashboard

**Stack**: Great Expectations, Python, PostgreSQL, Prometheus, Grafana, Docker

**What I Built**: End-to-end observability platform with data quality validation, metadata management, SLA monitoring, anomaly detection, and alerting.

**Key Skills**: Data quality engineering, observability, metadata management, SLA monitoring, anomaly detection, reliability engineering.

## Documentation

- [Setup Guide](docs/setup.md)
- [Architecture Details](docs/architecture.md)
- [Architecture Diagrams](architecture/diagram.md)

## License

MIT

## Author

Built as part of a data engineering portfolio demonstrating production-grade observability patterns and best practices.
