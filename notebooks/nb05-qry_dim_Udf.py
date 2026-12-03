# Databricks notebook source
spark.sql("""
          CREATE OR REPLACE FUNCTION pdf_product_catalog.products_info.get_return_policy( policy_name STRING) RETURNS tablE (policy STRING, policy_details STRING, laste_updated DATE) COMMENT 'returns the details of policy' LANGUAGE SQL RETURN (SELECT policy_type, policy_details, last_updated_date FROM pdf_product_catalog.products_info.rag_cust_policies WHERE policy_type = policy_name LIMIT 1) 
          """)

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from pdf_product_catalog.products_info.get_return_policy("Return Policy")

# COMMAND ----------

# DBTITLE 1,create get_service_history udf
spark.sql("""
          CREATE OR REPLACE FUNCTION pdf_product_catalog.products_info.get_service_history( user_email STRING) RETURNS tablE (return_last_12_months INT, issue_category STRING, today_date DATE) COMMENT 'returns the customer service details ' LANGUAGE SQL RETURN (SELECT count(*) return_last_12_months,
    d.issue_category, now() as today_date
FROM pdf_product_catalog.products_info.rag_cust_service          AS c
JOIN pdf_product_catalog.products_info.rag_cust_service_details   AS d
  ON c.customer_id = d.customer_id where c.email = user_email  group by d.issue_category)
          """)

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from pdf_product_catalog.products_info.get_service_history("marcus.tan@example.org")