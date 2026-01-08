# Architecture Diagram

## System Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        P1[Pipeline 1]
        P2[Pipeline 2]
        P3[Pipeline 3]
        T1[Table 1]
        T2[Table 2]
    end

    subgraph "Collection Layer"
        MC[Metadata Collector]
        QC[Quality Checker]
        P1 --> MC
        P2 --> MC
        P3 --> MC
        T1 --> QC
        T2 --> QC
    end

    subgraph "Processing Layer"
        GE[Great Expectations]
        AD[Anomaly Detector]
        PROF[Data Profiler]
        SLA[SLA Monitor]
        
        MC --> GE
        QC --> GE
        GE --> AD
        GE --> PROF
        MC --> SLA
    end

    subgraph "Storage Layer"
        MD[Metadata DB<br/>PostgreSQL]
        TS[Time Series DB<br/>Prometheus]
        GE --> MD
        AD --> TS
        SLA --> TS
        PROF --> MD
    end

    subgraph "Alerting Layer"
        AM[Alert Manager]
        SLACK[Slack]
        EMAIL[Email]
        PD[PagerDuty]
        
        TS --> AM
        MD --> AM
        AM --> SLACK
        AM --> EMAIL
        AM --> PD
    end

    subgraph "Visualization"
        GRAF[Grafana]
        DASH[Dashboard API]
        TS --> GRAF
        MD --> DASH
    end

    style GE fill:#FF6B35
    style AD fill:#F7931E
    style SLA fill:#FFD23F
    style AM fill:#00ADF1
```

## Data Quality Flow

```mermaid
sequenceDiagram
    participant DS as Data Source
    participant GE as Great Expectations
    participant VAL as Validator
    participant MD as Metadata DB
    participant AM as Alert Manager

    DS->>GE: Trigger Validation
    GE->>VAL: Run Expectations
    VAL->>GE: Validation Results
    GE->>MD: Store Results
    GE->>AM: Check Violations
    AM->>AM: Send Alerts
```

## SLA Monitoring Flow

```mermaid
graph LR
    subgraph "SLA Checks"
        F[Freshness]
        C[Completeness]
        L[Latency]
        A[Availability]
    end

    subgraph "Thresholds"
        FT[Freshness: 60 min]
        CT[Completeness: 95%]
        LT[Latency: 30 min]
        AT[Availability: 99.9%]
    end

    F --> FT
    C --> CT
    L --> LT
    A --> AT

    FT -->|Violation| ALERT[Alert]
    CT -->|Violation| ALERT
    LT -->|Violation| ALERT
    AT -->|Violation| ALERT
```

## Lineage Tracking

```mermaid
graph TB
    subgraph "Source"
        API[REST API]
        DB[Database]
        FILE[Files]
    end

    subgraph "Processing"
        ETL[ETL Pipeline]
        TRANS[Transform]
    end

    subgraph "Destination"
        DW[Data Warehouse]
        LAKE[Data Lake]
    end

    API -->|Lineage| ETL
    DB -->|Lineage| ETL
    FILE -->|Lineage| ETL
    ETL -->|Lineage| TRANS
    TRANS -->|Lineage| DW
    TRANS -->|Lineage| LAKE
```

## Anomaly Detection

```mermaid
graph LR
    subgraph "Detection Methods"
        STAT[Statistical]
        ML[ML-Based]
        RULE[Rule-Based]
    end

    subgraph "Anomaly Types"
        VOL[Volume]
        DRIFT[Drift]
        SCHEMA[Schema]
        QUAL[Quality]
    end

    STAT --> VOL
    ML --> DRIFT
    RULE --> SCHEMA
    STAT --> QUAL
```
