# rag-pdf-demo

PDF product-catalog RAG + AI agent: 25 product PDFs → PyPDF2 extraction → enrichment + XML-tagged indexed docs → Databricks Vector Search (HYBRID index) → tool-calling chat app.

## Structure

- `rag-pdf-demo.csv` — full project inventory (objects, libraries, secrets refs)
- `sql/` — setup, table DDLs, UC functions, vector index DDL, per-table seed data
- `notebooks/` — 8 project notebooks (Databricks source format)
- `app/` — Databricks App `products-info-agent` source (app.py, app.yaml, requirements.txt)

## Unity Catalog objects

- Catalog `pdf_product_catalog`, schema `products_info`, volume `product_pdfs` (25 product PDFs at `.../product_pdfs/rag_products_pdf/`)
- Tables: `rag_products` (25), `product_docs` (25), `rag_products_combined` (25, vector index source), `rag_cust_policies` (6), `rag_cust_service` (100), `rag_cust_service_details` (578)
- UC functions: `get_return_policy`, `get_service_history` (agent tools)

## Vector search

- Endpoint `vs_pdf_endpoint` (STANDARD) — create via UI/SDK
- Index `product_docs_index` (Delta Sync over `rag_products_combined`, PK `product_id`, embedding `databricks-qwen3-embedding-0-6b` on `indexed_doc`, HYBRID, 25/25 indexed)

## App

`products-info-agent` — Flask chat + tool-calling loop (DatabricksOpenAI + UCFunctionToolkit + VectorSearchRetrieverTool), gunicorn port 8000, LLM `system.ai.gpt-oss-120b`.

⚠️ `CREATE OR REPLACE FUNCTION` drops EXECUTE grants — re-grant to the app service principal and redeploy after any function change.

## Run order

1. `sql/setup` + `sql/tables` + `sql/functions` + seeds
2. Load PDFs into the volume, run `notebooks/NB1_Rag_Pdf_Reader.py` → `product_docs`
3. `NB2_Pdf_doc_Enrich_pdf.py` → `rag_products_combined`
4. Create endpoint + run `sql/vector_search/00_create_vector_index.sql`
5. Deploy `app/` via Databricks Apps
