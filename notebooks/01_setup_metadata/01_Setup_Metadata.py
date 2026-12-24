# Databricks notebook source
# DBTITLE 1,Create Tables
# MAGIC %sql
# MAGIC -- =====================================================
# MAGIC -- CATALOG & SCHEMA
# MAGIC -- =====================================================
# MAGIC
# MAGIC CREATE CATALOG IF NOT EXISTS banking;
# MAGIC CREATE SCHEMA IF NOT EXISTS banking.metadata;
# MAGIC
# MAGIC
# MAGIC -- =====================================================
# MAGIC -- 1️⃣ metadata.tables
# MAGIC -- Static registry of logical tables
# MAGIC -- =====================================================
# MAGIC
# MAGIC CREATE TABLE IF NOT EXISTS banking.metadata.tables (
# MAGIC     table_id            INT,
# MAGIC     table_name          STRING,
# MAGIC     source_system       STRING,        -- sqlserver / blob
# MAGIC     source_schema       STRING,        -- dbo (null for blob)
# MAGIC     source_table        STRING,        -- table name (null for blob)
# MAGIC     source_path         STRING,        -- blob path (null for sqlserver)
# MAGIC     target_layer        STRING,        -- silver/gold
# MAGIC     bronze_schema       STRING,        -- bronze
# MAGIC     silver_schema       STRING,        -- silver
# MAGIC     gold_schema         STRING,        -- gold
# MAGIC     active_flag         BOOLEAN,
# MAGIC     load_order          INT,
# MAGIC     created_at          TIMESTAMP
# MAGIC )
# MAGIC USING DELTA;
# MAGIC
# MAGIC -- =====================================================
# MAGIC -- 2️⃣ metadata.table_parameters
# MAGIC -- Processing configuration (load type, PK, watermark)
# MAGIC -- =====================================================
# MAGIC
# MAGIC CREATE TABLE IF NOT EXISTS banking.metadata.table_parameters (
# MAGIC     table_id            INT,
# MAGIC     parameter_name      STRING,        -- load_type / primary_key / watermark_column
# MAGIC     parameter_value     STRING,
# MAGIC     created_at          TIMESTAMP
# MAGIC )
# MAGIC USING DELTA;
# MAGIC
# MAGIC
# MAGIC -- =====================================================
# MAGIC -- 3️⃣ metadata.table_watermarks
# MAGIC -- Stores last successful watermark per table
# MAGIC -- =====================================================
# MAGIC
# MAGIC CREATE TABLE IF NOT EXISTS banking.metadata.table_watermarks (
# MAGIC     table_id                INT,
# MAGIC     last_watermark_value    STRING,     -- flexible type storage
# MAGIC     last_updated_at         TIMESTAMP,
# MAGIC     last_run_id             BIGINT
# MAGIC )
# MAGIC USING DELTA
# MAGIC PARTITIONED BY (table_id);
# MAGIC
# MAGIC
# MAGIC -- =====================================================
# MAGIC -- 4️⃣ metadata.pipeline_runs
# MAGIC -- Execution audit table
# MAGIC -- =====================================================
# MAGIC
# MAGIC CREATE TABLE IF NOT EXISTS banking.metadata.pipeline_runs (
# MAGIC     run_id              BIGINT,
# MAGIC     table_id            INT,
# MAGIC     layer               STRING,        -- Bronze / Silver / Gold
# MAGIC     start_time          TIMESTAMP,
# MAGIC     end_time            TIMESTAMP,
# MAGIC     status              STRING,        -- SUCCESS / FAILED
# MAGIC     number_of_records     BIGINT,
# MAGIC     error_message       STRING
# MAGIC )
# MAGIC USING DELTA
# MAGIC PARTITIONED BY (table_id);
# MAGIC

# COMMAND ----------

# DBTITLE 1,Create Source Volume
# MAGIC %sql
# MAGIC -- COMMAND ----------
# MAGIC
# MAGIC -- DBTITLE 1,Create Source Volume
# MAGIC -- =====================================================
# MAGIC -- CREATE SOURCE SCHEMA
# MAGIC -- =====================================================
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS banking.source;
# MAGIC
# MAGIC
# MAGIC -- =====================================================
# MAGIC -- CREATE VOLUME FOR SOURCE FILES (BLOB LANDING)
# MAGIC -- =====================================================
# MAGIC
# MAGIC CREATE VOLUME IF NOT EXISTS banking.source.volume;

# COMMAND ----------

# DBTITLE 1,Insert Into Metadata.tables
# MAGIC %sql
# MAGIC
# MAGIC -- =====================================================
# MAGIC -- INSERT INTO metadata.tables
# MAGIC -- =====================================================
# MAGIC
# MAGIC INSERT INTO banking.metadata.tables VALUES
# MAGIC -- 1. Customers (SQL Server)
# MAGIC (1, 'customers', 'postgres', 'banking', 'customers', NULL, 'silver', 'bronze', 'silver', NULL, TRUE, 1, current_timestamp()),
# MAGIC
# MAGIC -- 2. Accounts (SQL Server)
# MAGIC (2, 'accounts', 'postgres', 'banking', 'accounts', NULL, 'silver', 'bronze', 'silver', NULL, TRUE, 2, current_timestamp()),
# MAGIC
# MAGIC -- 3. Transactions (SQL Server)
# MAGIC (3, 'transactions', 'postgres', 'banking', 'transactions', NULL, 'silver', 'bronze', 'silver', NULL, TRUE, 3, current_timestamp()),
# MAGIC
# MAGIC -- 4. Branches (SQL Server - Full Load)
# MAGIC (4, 'branches', 'postgres', 'banking', 'branches', NULL, 'silver', 'bronze', 'silver', NULL, TRUE, 4, current_timestamp()),
# MAGIC
# MAGIC -- 5. Credit Bureau Reports (Blob CSV)
# MAGIC (5, 'credit_bureau_reports', 'blob', NULL, NULL,
# MAGIC  '/Volumes/banking/source/volume/credit_bureau_reports/', 'silver',
# MAGIC  'bronze', 'silver', NULL, TRUE, 5, current_timestamp()),
# MAGIC
# MAGIC -- 6. Payment Gateway Logs (Blob CSV)
# MAGIC (6, 'payment_gateway_logs', 'blob', NULL, NULL,
# MAGIC  '/Volumes/banking/source/volume/payment_gateway_logs/', 'silver',
# MAGIC  'bronze', 'silver', NULL, TRUE, 6, current_timestamp());

# COMMAND ----------

# DBTITLE 1,Insert Metadata into table_parameter
# MAGIC %sql
# MAGIC -- =====================================================
# MAGIC -- INSERT INTO metadata.table_parameters
# MAGIC -- =====================================================
# MAGIC
# MAGIC INSERT INTO banking.metadata.table_parameters VALUES
# MAGIC
# MAGIC -- ================= CUSTOMERS =================
# MAGIC (1, 'load_type', 'MERGE', current_timestamp()),
# MAGIC (1, 'primary_key', 'customer_id', current_timestamp()),
# MAGIC (1, 'watermark_column', 'updated_at', current_timestamp()),
# MAGIC
# MAGIC -- ================= ACCOUNTS =================
# MAGIC (2, 'load_type', 'MERGE', current_timestamp()),
# MAGIC (2, 'primary_key', 'account_id', current_timestamp()),
# MAGIC (2, 'watermark_column', 'updated_at', current_timestamp()),
# MAGIC
# MAGIC -- ================= TRANSACTIONS =================
# MAGIC (3, 'load_type', 'APPEND', current_timestamp()),
# MAGIC (3, 'primary_key', 'txn_id', current_timestamp()),
# MAGIC (3, 'watermark_column', 'txn_timestamp', current_timestamp()),
# MAGIC
# MAGIC -- ================= BRANCHES =================
# MAGIC (4, 'load_type', 'FULL', current_timestamp()),
# MAGIC (4, 'primary_key', 'branch_code', current_timestamp()),
# MAGIC
# MAGIC -- ================= CREDIT BUREAU REPORTS =================
# MAGIC (5, 'load_type', 'MERGE', current_timestamp()),
# MAGIC (5, 'primary_key', 'customer_id', current_timestamp()),
# MAGIC (5, 'watermark_column', 'bureau_pull_date', current_timestamp()),
# MAGIC
# MAGIC -- ================= PAYMENT GATEWAY LOGS =================
# MAGIC (6, 'load_type', 'APPEND', current_timestamp()),
# MAGIC (6, 'primary_key', 'txn_id', current_timestamp()),
# MAGIC (6, 'watermark_column', 'processed_timestamp', current_timestamp());
# MAGIC
# MAGIC
# MAGIC
# MAGIC -- =====================================================
# MAGIC -- OPTIONAL: INITIALIZE WATERMARK TABLE
# MAGIC -- (Only for INCREMENTAL tables)
# MAGIC -- =====================================================
# MAGIC
# MAGIC INSERT INTO banking.metadata.table_watermarks VALUES
# MAGIC (1, '1900-01-01 00:00:00', current_timestamp(), NULL),
# MAGIC (2, '1900-01-01 00:00:00', current_timestamp(), NULL),
# MAGIC (3, '1900-01-01 00:00:00', current_timestamp(), NULL),
# MAGIC (5, '1900-01-01 00:00:00', current_timestamp(), NULL),
# MAGIC (6, '1900-01-01 00:00:00', current_timestamp(), NULL);

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC INSERT INTO banking.metadata.tables
# MAGIC VALUES (7,'customer_360','silver',NULL,NULL,NULL,'gold',NULL,NULL,'gold',TRUE,1,current_timestamp()
# MAGIC );
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC INSERT INTO banking.metadata.tables VALUES(8,'branch_performance','silver',NULL,NULL,NULL,'gold',NULL,NULL,'gold',TRUE,
# MAGIC 2,
# MAGIC current_timestamp()
# MAGIC ),
# MAGIC (9,'transaction_channel_summary','silver',NULL,NULL,NULL,'gold',NULL,NULL,'gold',TRUE,3,current_timestamp()),
# MAGIC (10,'daily_bank_kpi','silver',NULL,NULL,NULL,'gold',NULL,NULL,'gold',TRUE,4,current_timestamp());

# COMMAND ----------

# MAGIC %sql
# MAGIC INSERT INTO banking.metadata.tables VALUES (11,'risk_customer_summary','silver',NULL,NULL,NULL,'gold',NULL,NULL,'gold',TRUE,
# MAGIC     5,
# MAGIC     current_timestamp()
# MAGIC );
# MAGIC

# COMMAND ----------

# =====================================================
# Permanent cleanup: Remove duplicate metadata rows
# Keeps one row per table_id.
# Preference: active row, higher load_order, latest created_at.
# Run only this cell for cleanup. Do not Run All.
# =====================================================

from pyspark.sql.window import Window
from pyspark.sql.functions import col, count, row_number

metadata_df = spark.table("banking.metadata.tables")

before_count = metadata_df.count()
print("Before metadata rows:", before_count)

duplicate_df = (
    metadata_df
    .groupBy("table_id")
    .agg(count("*").alias("row_count"))
    .filter(col("row_count") > 1)
    .orderBy("table_id")
)

duplicate_table_ids = [row.table_id for row in duplicate_df.collect()]
print("Duplicate table_ids:", duplicate_table_ids)

if not duplicate_table_ids:
    print("No duplicate metadata rows found. Nothing changed.")
else:
    window_spec = Window.partitionBy("table_id").orderBy(
        col("active_flag").desc(),
        col("load_order").desc(),
        col("created_at").desc()
    )

    deduped_df = (
        metadata_df
        .withColumn("rn", row_number().over(window_spec))
        .filter(col("rn") == 1)
        .drop("rn")
    )

    print("Rows after dedupe calculation:", deduped_df.count())

    (
        deduped_df.write
        .format("delta")
        .mode("overwrite")
        .saveAsTable("banking.metadata.tables")
    )

    print("Duplicate metadata rows removed permanently.")

after_df = spark.table("banking.metadata.tables")
print("After metadata rows:", after_df.count())

print("Gold metadata rows:")
display(
    after_df
    .filter(col("table_id") >= 7)
    .orderBy("table_id")
)