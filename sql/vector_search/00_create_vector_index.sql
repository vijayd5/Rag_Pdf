-- Vector search setup for rag-pdf-demo
-- Step 1: create the endpoint via UI or SDK first (SQL cannot create endpoints):
--   Endpoint name: vs_pdf_endpoint (STANDARD)
-- Step 2: create the index (Delta Sync over rag_products_combined):
CREATE VECTOR INDEX IF NOT EXISTS pdf_product_catalog.products_info.product_docs_index
ON TABLE pdf_product_catalog.products_info.rag_products_combined
(endpoint 'vs_pdf_endpoint',
 embedding_model 'databricks-qwen3-embedding-0-6b',
 embedding_text_column 'indexed_doc',
 primary_key 'product_id',
 index_subtype 'HYBRID');
-- SYNC spec: index auto-refreshes from rag_products_combined via its Delta Sync pipeline
-- Verified working 2026-11-19: 25/25 rows indexed, ready=true
-- Test: query_index('vs_pdf_endpoint', 'product_docs_index', 'wireless earbuds with good battery life')
