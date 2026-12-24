SELECT * FROM banking.metadata.tables

-- COMMAND ----------

SELECT * FROM banking.metadata.table_parameters

-- COMMAND ----------

SELECT * FROM banking.metadata.pipeline_runs ORDER BY start_time DESC

-- COMMAND ----------

SELECT t.table_name, table_parameters.parameter_value FROM banking.metadata.tables t JOIN banking.metadata.table_parameters WHERE t.table_id = table_parameters.table_id AND table_parameters.parameter_name='load_type'

-- COMMAND ----------

SELECT * FROM banking.metadata.table_watermarks

-- COMMAND ----------

-- COMMAND ----------

-- DBTITLE 1,Verify Metadata Setup
-- Expected: tables 11, table_parameters 17, table_watermarks 5, pipeline_runs 0
SELECT 'tables' AS metadata_table, COUNT(*) AS row_count FROM banking.metadata.tables
UNION ALL
SELECT 'table_parameters', COUNT(*) FROM banking.metadata.table_parameters
UNION ALL
SELECT 'table_watermarks', COUNT(*) FROM banking.metadata.table_watermarks
UNION ALL
SELECT 'pipeline_runs', COUNT(*) FROM banking.metadata.pipeline_runs
ORDER BY metadata_table;
