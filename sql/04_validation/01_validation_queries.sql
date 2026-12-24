-- FinBank validation queries for Databricks SQL
-- Run these queries after the master pipeline completes.

-- =====================================================
-- 1. Metadata row counts
-- =====================================================
SELECT 'tables' AS metadata_table, COUNT(*) AS row_count FROM banking.metadata.tables
UNION ALL
SELECT 'table_parameters', COUNT(*) FROM banking.metadata.table_parameters
UNION ALL
SELECT 'table_watermarks', COUNT(*) FROM banking.metadata.table_watermarks
UNION ALL
SELECT 'pipeline_runs', COUNT(*) FROM banking.metadata.pipeline_runs
ORDER BY metadata_table;

-- =====================================================
-- 2. Metadata tables configuration
-- =====================================================
SELECT *
FROM banking.metadata.tables
ORDER BY table_id;

-- =====================================================
-- 3. Watermarks by table
-- =====================================================
SELECT
    t.table_id,
    t.table_name,
    w.last_watermark_value,
    w.last_updated_at,
    w.last_run_id
FROM banking.metadata.tables t
LEFT JOIN banking.metadata.table_watermarks w
    ON t.table_id = w.table_id
ORDER BY t.table_id;

-- =====================================================
-- 4. Pipeline run status summary
-- =====================================================
SELECT
    status,
    COUNT(*) AS run_count
FROM banking.metadata.pipeline_runs
GROUP BY status
ORDER BY status;

-- =====================================================
-- 5. Latest pipeline runs
-- =====================================================
SELECT
    run_id,
    table_id,
    layer,
    start_time,
    end_time,
    status,
    number_of_records,
    error_message
FROM banking.metadata.pipeline_runs
ORDER BY start_time DESC
LIMIT 50;

-- =====================================================
-- 6. Silver layer row counts
-- =====================================================
SELECT 'accounts' AS silver_table, COUNT(*) AS row_count FROM banking.silver.accounts
UNION ALL
SELECT 'branches', COUNT(*) FROM banking.silver.branches
UNION ALL
SELECT 'credit_bureau_reports', COUNT(*) FROM banking.silver.credit_bureau_reports
UNION ALL
SELECT 'customers', COUNT(*) FROM banking.silver.customers
UNION ALL
SELECT 'payment_gateway_logs', COUNT(*) FROM banking.silver.payment_gateway_logs
UNION ALL
SELECT 'transactions', COUNT(*) FROM banking.silver.transactions
ORDER BY silver_table;

-- =====================================================
-- 7. Gold layer row counts
-- =====================================================
SELECT 'branch_performance' AS gold_table, COUNT(*) AS row_count FROM banking.gold.branch_performance
UNION ALL
SELECT 'customer_360', COUNT(*) FROM banking.gold.customer_360
UNION ALL
SELECT 'daily_bank_kpi', COUNT(*) FROM banking.gold.daily_bank_kpi
UNION ALL
SELECT 'risk_customer_summary', COUNT(*) FROM banking.gold.risk_customer_summary
UNION ALL
SELECT 'transaction_channel_summary', COUNT(*) FROM banking.gold.transaction_channel_summary
ORDER BY gold_table;

-- =====================================================
-- 8. Daily bank KPI sample
-- =====================================================
SELECT *
FROM banking.gold.daily_bank_kpi
LIMIT 10;
