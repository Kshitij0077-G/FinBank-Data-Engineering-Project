# FinBank Data Engineering Project

End-to-end banking data engineering project built using **Supabase Postgres**, **Databricks**, **Unity Catalog Volume**, **Apache Spark**, and **Delta Lake**.

The project loads banking source data from relational tables and CSV files, processes it through **Bronze, Silver, and Gold** layers, builds KPI tables, refreshes a Databricks dashboard, and sends an email notification after successful pipeline completion.

![FinBank Architecture](assets/architecture/finbank_architecture.png)

## Project Highlights

- Metadata-driven ingestion from Supabase Postgres and Unity Catalog Volume
- Incremental loading using watermark tracking
- Audit logging for every table and layer execution
- Bronze, Silver, and Gold medallion architecture
- 6 Silver tables and 5 Gold KPI tables
- Databricks Jobs orchestration with dashboard refresh task
- Lakeview dashboard with 4 analytical pages
- Automated success email with execution summary

## Dashboard Snapshot

| Metric | Value |
|---|---:|
| Total Customers | 5,000 |
| Total Deposits | 1.39bn |
| Total Transactions | 20,000 |
| High Risk Customers | 1,500 |

## Tech Stack

| Technology | Purpose |
|---|---|
| Supabase Postgres | Relational source system |
| Databricks Unity Catalog Volume | CSV file landing zone |
| Databricks | Lakehouse platform and job orchestration |
| Apache Spark | Distributed data processing |
| Delta Lake | Bronze, Silver, and Gold table format |
| Unity Catalog | Catalog, schema, and table governance |
| JDBC | Postgres source connectivity |
| Auto Loader | Unity Catalog Volume file ingestion |
| Databricks Lakeview | Dashboard and visualization |
| Python and SQL | Transformation, validation, and automation |

## Data Sources

### Supabase Postgres Tables

- accounts
- branches
- customers
- transactions

### Unity Catalog Volume CSV Files

- credit_bureau_reports
- payment_gateway_logs

## Medallion Architecture

| Layer | Purpose | Tables |
|---|---|---|
| Bronze | Raw ingested source data | Raw source tables and files |
| Silver | Cleaned and conformed data | customers, accounts, transactions, branches, credit_bureau_reports, payment_gateway_logs |
| Gold | Business-ready KPI tables | customer_360, branch_performance, transaction_channel_summary, daily_bank_kpi, risk_customer_summary |

## Metadata, Watermark, and Audit

The pipeline is metadata-driven. Table configuration, watermark values, and audit records are maintained in the metadata layer.

Audit records capture:

- Table name
- Layer name
- Start time
- End time
- Execution status
- Number of records processed
- Error message



## Pipeline Orchestration

The complete flow is orchestrated using Databricks Jobs through the master pipeline `FinBank_Master_Pipeline`.

```text
Source_To_Silver_BLOB ──────┐
                            ├──> Silver_To_Gold ──┬──> FinBank_Dashboard
Source_To_Silver_POSTGRES ──┘                     └──> Send_Email_Notification
```

Detailed orchestration documentation is available here:

[FinBank Master Pipeline Orchestration](orchestration/finbank_master_pipeline.md)

### Master Pipeline DAG

![FinBank Master Pipeline DAG](assets/pipeline/01_finbank_master_pipeline_dag.png)

### Master Pipeline Success Run

![FinBank Master Pipeline Success Run](assets/pipeline/02_finbank_master_pipeline_success_run.png)

| Task | Status | Duration |
|---|---|---:|
| Source_To_Silver_BLOB | Succeeded | 7m 11s |
| Source_To_Silver_POSTGRES | Succeeded | 4m 46s |
| Silver_To_Gold | Succeeded | 13m 3s |
| FinBank_Dashboard | Succeeded | 1m 1s |
| Send_Email_Notification | Succeeded | 18s |

## Dashboard

The Databricks Lakeview dashboard contains 4 pages for executive, customer, branch, gateway, and device analysis.

Dashboard file:

```text
dashboards/finbank_dashboard.lvdash.json
```

### 1. Executive Dashboard

![Executive Dashboard](assets/dashboard/01_finbank_executive_dashboard.png)

### 2. Customers Insights

![Customers Insights](assets/dashboard/02_finbank_customers_insights.png)

### 3. Branch Performance

![Branch Performance](assets/dashboard/03_finbank_branch_performance.png)

### 4. Gateway and Device Insights

![Gateway and Device Insights](assets/dashboard/04_finbank_gateway_and_device_insights.png)

## Email Notification

After successful pipeline completion, an automated email notification is sent with the execution summary.

Subject:

```text
FinBank | SUCCESS | End to End Run
```

![FinBank Pipeline Success Email](assets/email/01_finbank_pipeline_success_email.png)

The email summary confirms successful execution of Silver and Gold tables with record counts and error status.


## Project Structure

```text
FinBank-Data-Engineering-Project
├── assets
│   ├── architecture
│   ├── dashboard
│   ├── email
│   └── pipeline
├── config
│   └── pipeline_config.example.json
├── dashboards
│   └── finbank_dashboard.lvdash.json
├── data
│   ├── incremental
│   ├── raw
│   └── sample
├── docs
│   └── execution_guide.md
├── notebooks
│   ├── 01_setup_metadata
│   ├── 02_source_to_silver
│   ├── 03_silver_to_gold
│   │   └── gold_transformations
│   └── 04_email_notification
├── orchestration
│   └── finbank_master_pipeline.md
├── sql
│   ├── 01_supabase_setup
│   ├── 02_metadata_setup
│   ├── 03_incremental_data
│   └── 04_validation
├── .gitignore
└── README.md
```

## Repository Guide

| Folder | Purpose |
|---|---|
| assets | Architecture, pipeline, dashboard, and email screenshots |
| config | Example pipeline configuration with placeholders |
| dashboards | Databricks Lakeview dashboard file |
| data | Raw, incremental, and sample CSV files |
| docs | Project execution guide |
| notebooks | Databricks notebooks exported as Python source files |
| orchestration | Master pipeline task and dependency documentation |
| sql | Supabase setup, metadata setup, incremental data, and validation SQL |

## How to Run

Detailed step-by-step execution instructions are available here:

[Project Execution Guide](docs/execution_guide.md)

High-level execution order:

1. Create and load Supabase Postgres source tables.
2. Upload raw CSV files to Unity Catalog Volume.
3. Configure Databricks catalog, schemas, metadata, and secret scope.
4. Run source-to-silver tasks for Unity Catalog Volume and Postgres.
5. Load incremental data and rerun source-to-silver tasks.
6. Run Silver-to-Gold transformation.
7. Refresh the Databricks dashboard.
8. Run the complete `FinBank_Master_Pipeline`.
9. Validate tables, audit records, dashboard, and success email.

Example configuration reference:

[Pipeline Config Example](config/pipeline_config.example.json)

## Validation

Validation SQL is available here:

```text
sql/04_validation/01_validation_queries.sql
```

Validation checks include:

- Bronze, Silver, and Gold table availability
- Silver and Gold record counts
- Audit execution status
- Watermark updates
- Dashboard data availability
- Email notification status

## Security Note

- Passwords, tokens, and app passwords are not stored in this repository.
- Credentials are managed through Databricks secret scope.
- Configuration files in this repository contain placeholders only.
- Local reference files are excluded through `.gitignore`.

## Future Enhancements

- Add failure email notification with error summary
- Add automated data quality checks for Silver and Gold layers
- Schedule the master pipeline for daily execution
- Add CI/CD deployment using Databricks Asset Bundles
- Add data lineage and table documentation in Unity Catalog
- Extend dashboard with drill-down filters and trend analysis

## Conclusion

This project demonstrates a complete banking lakehouse pipeline covering source ingestion, incremental processing, medallion architecture, KPI modelling, job orchestration, dashboarding, audit logging, and automated email notification.