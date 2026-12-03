# Databricks notebook source
#install pyPDF2
%pip install PyPDF2

#resetart the kernal using dbutils
dbutils.library.restartPython()


# COMMAND ----------

# MAGIC %md
# MAGIC ### 1.discover pdf files

# COMMAND ----------

#set path
 
source_path= "/Volumes/pdf_product_catalog/products_info/product_pdfs/rag_products_pdf/"
#list files
files = dbutils.fs.ls(source_path)

#filter for pdf files
pdf_files = [file.path for file in files if file.name.endswith(".pdf")]
#print pdf files count
print(f"Number of PDF files: {len(pdf_files)}")

#list the files with their names
for file in pdf_files:
  print(file)


# COMMAND ----------

# MAGIC %md
# MAGIC #### 2.reading pdf contents

# COMMAND ----------

# DBTITLE 1,extract_text_from_pdf
#extracting file contents
import PyPDF2
import io

def extract_text_from_pdf(file_path):
    """
    Extracts text from a PDF file and returns it as a string.
    Arguments : filepath : full path of the PDF file in DBS/volumes
    return : extracted test
    """
    try:
        with open(file_path, "rb") as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text()
            return text
    except Exception as e:
        print(f"Error: {e}")


# COMMAND ----------

# MAGIC %md
# MAGIC ### 3. process all pdf files

# COMMAND ----------

# DBTITLE 1,process all pdf files
#initialize list to store results
product_data = []

#process each pdf file
for pdf_file in pdf_files:
    #get the file name from the full path
    file_name = pdf_file.split("/")[-1]
    print(f"processing :{file_name}")

    #get product_name
    product_name = file_name.replace(".pdf","")

    #extract pdf contents
    full_path = f"{source_path}{file_name}"
    product_desc = extract_text_from_pdf(full_path)

    if product_desc:
        product_data.append({
        "product_name":product_name,
        "product_desc":product_desc
        })
        print(f" successfully extracted.|len(product_data):{len(product_data)}")
    else:
        print(f"Error: Unable to extract text from {file_name}")



# COMMAND ----------

# MAGIC %md
# MAGIC ### create table to save pdf

# COMMAND ----------

# DBTITLE 1,create table to save pdf
from pyspark.sql.types import (
    StructType,    StructField,StringType,
    IntegerType,
    DoubleType,
    TimestampType,
)
from pyspark.sql.functions import col, lit

# Define the schema for the DataFrame
schema = StructType(
    [
        StructField("product_name", StringType()),
        StructField("product_desc", StringType()),
    ]
)
df = spark.createDataFrame(product_data, schema)
df.printSchema()

table_name = "pdf_product_catalog.products_info.product_docs"
print(f"writting to table: {table_name}")
df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(table_name)
print(f"Data written to table: {table_name}")

# COMMAND ----------

# DBTITLE 1,join product_docs with rag_products
# MAGIC %md
# MAGIC ### 4. join product_docs with rag_products on product_name
# MAGIC
# MAGIC Both tables share the same `product_name` (derived from the PDF file names),
# MAGIC so they join 1:1 - 25 products match on exact equality.

# COMMAND ----------

# DBTITLE 1,join product_docs with rag_products
#join rag_products (product metadata) with product_docs (pdf descriptions)
joined_df = spark.sql("""
  SELECT r.product_id,
         r.product_name,
         r.product_category,
         r.product_sub_category,
         LEFT(d.product_desc, 80) AS product_desc_preview
  FROM pdf_product_catalog.products_info.rag_products r
  JOIN pdf_product_catalog.products_info.product_docs d
    ON r.product_name = d.product_name
""")

print(f"joined rows: {joined_df.count()}")
display(joined_df)

# COMMAND ----------

# MAGIC %md
# MAGIC ### summary
# MAGIC ####
# MAGIC #### pdf files are read and joined with products table