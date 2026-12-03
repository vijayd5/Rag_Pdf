# Databricks notebook source
# DBTITLE 1,Install vector search client
# MAGIC %pip install databricks-vectorsearch
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

import os
from databricks.vector_search.client import VectorSearchClient

workspace_url = os.environ.get("WORKSPACE_URL")
sp_client_id = os.environ.get("SP_CLIENT_ID")
sp_client_secret = os.environ.get("SP_CLIENT_SECRET")

vsc = VectorSearchClient(
    workspace_url=workspace_url,
    service_principal_client_id=sp_client_id,
    service_principal_client_secret=sp_client_secret
)

index = vsc.get_index(endpoint_name="vs_pdf_endpoint", index_name="pdf_product_catalog.products_info.product_docs_index")

index.similarity_search(num_results=3, columns=["indexed_doc","product_id"], query_text="FrostFree DoubleDoor Refrigerator ", query_type="HYBRID")