# FinBank Project Execution Guide

This guide explains the execution order for the FinBank Data Engineering Project.

## Prerequisites

- Supabase project with Postgres database
- Databricks Unity Catalog Volume for CSV file landing
- Databricks workspace with Unity Catalog enabled
- Databricks secret scope for Supabase and email credentials
- Gmail app password for email notification, stored only in secret scope

Do not store passwords, tokens, or app passwords in GitHub files.

## Step 1: Supabase Source Setup

Run the Supabase SQL files in order:

```text
sql/01_supabase_setup/01_create_tables_postgres.sql
sql/01_supabase_setup/02_insert_historical_data_postgres.sql
```

This creates and loads the source tables:

- accounts
- branches
- customers
- transactions

## Step 2: Unity Catalog Volume Source Setup

Upload the raw CSV files to Unity Catalog Volume path `/Volumes/banking/source/volume`:

```text
data/raw/credit_bureau_reports_1.csv
data/raw/payment_gateway_logs_1.csv
```

## Step 3: Databricks Metadata Setup

Run metadata setup files and notebooks:

```text
sql/02_metadata_setup/01_setup_metadata.sql
sql/02_metadata_setup/02_check_metadata.sql
notebooks/01_setup_metadata/01_Setup_Metadata.py
notebooks/01_setup_metadata/02_Check_Metadata.py
```

Metadata is used for table configuration, watermark tracking, and audit logging.

## Step 4: Secret Scope Setup

Configure credentials using Databricks secret scope:

```text
notebooks/02_source_to_silver/00_Setup_Secret_Scope_supabase.py
```

Keep all secret values outside the Git repository.

## Step 5: Source to Silver Load

Run the source-to-silver job for both source systems:

```text
Source_To_Silver_BLOB
Source_To_Silver_POSTGRES
```

This loads source data into Bronze and then transforms it into Silver Delta tables.

Silver tables:

- customers
- accounts
- transactions
- branches
- credit_bureau_reports
- payment_gateway_logs

## Step 6: Incremental Data Load

For incremental testing, load incremental source data:

```text
sql/03_incremental_data/03_incremental_data_postgres.sql
data/incremental/credit_bureau_reports_2_incremental.csv
data/incremental/payment_gateway_logs_2_incremental.csv
```

Then rerun the source-to-silver tasks. Watermark logic should process only incremental records.

## Step 7: Silver to Gold Transformation

Run:

```text
Silver_To_Gold
```

Gold tables created:

- customer_360
- branch_performance
- transaction_channel_summary
- daily_bank_kpi
- risk_customer_summary

## Step 8: Dashboard

Import or open the dashboard file in Databricks:

```text
dashboards/finbank_dashboard.lvdash.json
```

Dashboard pages:

- Executive Dashboard
- Customers_insights
- Branch_Performance
- Gateway and Device Insights

## Step 9: Email Notification

Email notification notebook:

```text
notebooks/04_email_notification/01_Send_Email.py
```

On successful completion, email is sent with subject:

```text
FinBank | SUCCESS | End to End Run
```

## Step 10: Master Pipeline Run

Run the complete pipeline from Databricks Workflows:

```text
FinBank_Master_Pipeline
```

Expected task order:

```text
Source_To_Silver_BLOB ──────┐
                            ├──> Silver_To_Gold ──┬──> FinBank_Dashboard
Source_To_Silver_POSTGRES ──┘                     └──> Send_Email_Notification
```

## Validation

Run validation queries:

```text
sql/04_validation/01_validation_queries.sql
```

Validate:

- Bronze, Silver, and Gold tables are created
- Audit status is SUCCESS
- Watermark values are updated
- Gold KPI tables contain records
- Dashboard pages load without error
- Success email is received