-- Unity Catalog setup for rag-pdf-demo
CREATE CATALOG IF NOT EXISTS pdf_product_catalog;

CREATE SCHEMA IF NOT EXISTS pdf_product_catalog.products_info;

CREATE VOLUME IF NOT EXISTS pdf_product_catalog.products_info.product_pdfs;
-- Upload the 25 product catalog PDFs to:
-- /Volumes/pdf_product_catalog/products_info/product_pdfs/rag_products_pdf/*.pdf
