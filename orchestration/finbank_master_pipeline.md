# FinBank Master Pipeline Orchestration

## Pipeline Name

`FinBank_Master_Pipeline`

## Purpose

The master pipeline runs the complete FinBank data engineering flow end to end:

```text
Supabase Postgres + Unity Catalog Volume
        -> Bronze
        -> Silver
        -> Gold
        -> Dashboard Refresh
        -> Email Notification
```

## Task Flow

```text
Source_To_Silver_BLOB ──────┐
                            ├──> Silver_To_Gold ──┬──> FinBank_Dashboard
Source_To_Silver_POSTGRES ──┘                     └──> Send_Email_Notification
```

## Tasks

| Task Name | Task Type | Runs | Depends On | Purpose |
|---|---|---|---|---|
| Source_To_Silver_BLOB | Run Job | FinBank_Source_to_Silver | None | Loads Unity Catalog Volume CSV files into Bronze and Silver |
| Source_To_Silver_POSTGRES | Run Job | FinBank_Source_to_Silver | None | Loads Supabase Postgres tables into Bronze and Silver |
| Silver_To_Gold | Run Job | FinBank_Silver_To_Gold | Source_To_Silver_BLOB, Source_To_Silver_POSTGRES | Builds Gold KPI tables from Silver tables |
| FinBank_Dashboard | Dashboard | FinBank_Dashboard | Silver_To_Gold | Refreshes dashboard after Gold tables are updated |
| Send_Email_Notification | Notebook | 01_Send_Email | Silver_To_Gold | Sends pipeline success email with execution summary |

## Dependency Rules

- `Source_To_Silver_BLOB` and `Source_To_Silver_POSTGRES` run in parallel.
- `Silver_To_Gold` starts only after both source-to-silver tasks succeed.
- `FinBank_Dashboard` and `Send_Email_Notification` run after `Silver_To_Gold` succeeds.
- Dashboard and email tasks run in parallel with each other.

## Incremental Processing

- Source loading is metadata-driven.
- Watermark values are maintained in the metadata layer.
- Audit records capture table name, layer, start time, end time, status, record count, and error message.
- Incremental runs process only new or changed source records based on watermark logic.

## Success Criteria

The pipeline is successful when:

- All 5 master pipeline tasks show `Succeeded`.
- Silver tables are updated successfully.
- Gold KPI tables are updated successfully.
- Dashboard refresh completes successfully.
- Email notification is sent with subject `FinBank | SUCCESS | End to End Run`.

## Execution

For this project, the pipeline is executed from Databricks Workflows by running `FinBank_Master_Pipeline`. The same job can be scheduled in Databricks Jobs for recurring execution.