# Databricks notebook source
df_cust_view = spark.sql("""
CREATE OR REPLACE TEMP VIEW rag_cust_service_joined_vw AS
SELECT
    c.email,
    c.phone_number,
    c.address,
    c.interaction_id,
    d.issue_date,
    d.issue_category,
    d.issue_description,
    d.issue_status
FROM pdf_product_catalog.products_info.rag_cust_service          AS c
JOIN pdf_product_catalog.products_info.rag_cust_service_details   AS d
  ON c.customer_id = d.customer_id
""")

#display(df_cust_view)
