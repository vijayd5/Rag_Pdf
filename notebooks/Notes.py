# Databricks notebook source
# MAGIC %sql
# MAGIC /*
# MAGIC >>>Stage - A ->>> structured data from csv and unstructured data pdf loading into table and parsing pdf
# MAGIC 1) PDF files loading product_pdfs/rag_products/*.pdf
# MAGIC 2) CREATE TABLES using dim fact tables rag_cust_policies, rag_cust_service, rag_cust_service_details, rag_products
# MAGIC 3) PDF reader and save as tables as products_docs by PDF2 library imported
# MAGIC 4) enrich the PDF and load into rag_products_combined, verify the indexed_doc by placing in the browswe
# MAGIC
# MAGIC >>>Stage - B ->>>  vector serarch and uc functions for normal serarch 
# MAGIC 4) create vector index (AI serarch index -> product_docs_index
# MAGIC 5) create end point using the using product_docs_index called as vs_pdf_endpoint using "computer"
# MAGIC 6) use playground -> add_tools -> vector_search -> add using the product_docs_index
# MAGIC 7) use the query index option to test , disable re-ranking and ask the prompt from code and see the resonse
# MAGIC 8) also we can use the python and create a notebook to run
# MAGIC 9) test in the playground by asking the questions and check answers  (against the pdf)
# MAGIC 9) ucreate 2 functions one for getting the policy and to get the customer service aggregation
# MAGIC 10) add the tools-> as the UC and perform the test in the play ground
# MAGIC
# MAGIC STAGE C :Ai agenntic application creatioon and bundling deploying 
# MAGIC */