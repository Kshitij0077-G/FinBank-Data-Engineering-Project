# Databricks notebook source
# MAGIC %sql
# MAGIC SELECT * FROM banking.metadata.tables

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM banking.metadata.table_parameters

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM banking.metadata.pipeline_runs ORDER BY start_time DESC

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT t.table_name, table_parameters.parameter_value FROM banking.metadata.tables t JOIN banking.metadata.table_parameters WHERE t.table_id = table_parameters.table_id AND table_parameters.parameter_name='load_type'

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM banking.metadata.table_watermarks

# COMMAND ----------

# MAGIC %sql
# MAGIC -- COMMAND ----------
# MAGIC
# MAGIC -- DBTITLE 1,Verify Metadata Setup
# MAGIC -- Expected: tables 11, table_parameters 17, table_watermarks 5, pipeline_runs 0
# MAGIC SELECT 'tables' AS metadata_table, COUNT(*) AS row_count FROM banking.metadata.tables
# MAGIC UNION ALL
# MAGIC SELECT 'table_parameters', COUNT(*) FROM banking.metadata.table_parameters
# MAGIC UNION ALL
# MAGIC SELECT 'table_watermarks', COUNT(*) FROM banking.metadata.table_watermarks
# MAGIC UNION ALL
# MAGIC SELECT 'pipeline_runs', COUNT(*) FROM banking.metadata.pipeline_runs
# MAGIC ORDER BY metadata_table;