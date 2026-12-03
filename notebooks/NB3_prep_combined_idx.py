# Databricks notebook source
# MAGIC %md
# MAGIC ####rag_products_combined making queryable verctor serarh index

# COMMAND ----------

spark.sql(""" 
          ALTER TABLE pdf_product_catalog.products_info.rag_products_combined 
          SET TBLPROPERTIES('delta.enableChangeDataFeed' = 'true')
          """)