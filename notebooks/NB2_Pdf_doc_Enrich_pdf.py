# Databricks notebook source
# MAGIC %md
# MAGIC ### import  pyspark functions

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import StringType

# COMMAND ----------

# MAGIC %md
# MAGIC ### load source tables

# COMMAND ----------

#reading products
products_df = spark.table ("pdf_product_catalog.products_info.rag_products")
products_df.show(1)
products_df.printSchema()
products_df.orderBy(F.col("product_category")).show()

# COMMAND ----------

#reading products
products_docss_df = spark.table ("pdf_product_catalog.products_info.product_docs")
products_docss_df.show(1)
products_docss_df.printSchema()
#products_docs_df.orderBy(F.col("product_category")).show()

# COMMAND ----------

$md
### joining tables 

# COMMAND ----------

# DBTITLE 1,join with aliases A B
# set alias for products_df A, products_docss_df as B
A = products_df.alias("A")
B = products_docss_df.alias("B")

joined_df = A.join(B, A.product_name == B.product_name).select(
    F.col("A.product_name"),
    F.col("A.product_id"),
    F.col("A.products_description"),
    F.col("A.product_category"),
    F.col("A.product_sub_category"),
    F.col("B.product_desc").alias("products_documentation"),
)


display(joined_df.count())
joined_df.show(1)
joined_df.printSchema()
display(joined_df.limit(2))

# COMMAND ----------

# MAGIC %md
# MAGIC ### indexed dom column
# MAGIC ##### using category, sub category, name, document

# COMMAND ----------

# DBTITLE 1,indexed doc column
#index column using cate, sub cate, name, document from joined_df
indexed_df = joined_df.withColumn("indexed_doc",
    F.concat(
        F.lit ("<product_category>"),
        F.col ("product_category"),
        F.lit ("</product_category>\n"),
        F.lit ("<product_sub_category>"),
        F.col ("product_sub_category"),
        F.lit ("</product_sub_category>\n"),
        F.lit ("<product_name>"),
        F.col ("product_name"),
        F.lit ("</product_name>\n"),
        F.lit ("<products_documentation>\n"),
        F.col("products_documentation"),
        F.lit("\n</products_documentation>")
    )
)
#display(indexed_df)
indexed_df.printSchema()

sample_df_doc = indexed_df.select("indexed_doc").first()
print(f"{sample_df_doc["indexed_doc"] }")

# COMMAND ----------

# MAGIC %md
# MAGIC ### selecting columns finally

# COMMAND ----------

final_df = indexed_df.select(
    "product_id",
    "product_name",
    "products_documentation",
    "product_category",
    "product_sub_category",
    "indexed_doc",
)

#schema verify
final_df.printSchema

#check 3 rows
display(final_df.limit(3))



# COMMAND ----------

# MAGIC %md
# MAGIC #### writting into tag_products_combined table

# COMMAND ----------


#save the final_df into table
final_df.write.format("delta").mode("overwrite").option(
    "overwriteSchema", "true"
).saveAsTable("pdf_product_catalog.products_info.rag_products_combined")

chk_df = spark.table("pdf_product_catalog.products_info.rag_products_combined")
display(chk_df.count())

# COMMAND ----------

# MAGIC %md
# MAGIC ### summary
# MAGIC #### READY rag_products_combined
# MAGIC #### pdf enricnment is over and joined with products table and final index_doc column has category, subcategory, name, index_doc for further processing for vector, llm, ai Agent