CREATE TABLE IF NOT EXISTS pdf_product_catalog.products_info.rag_products_combined (
  product_id STRING,
  product_name STRING,
  products_documentation STRING,
  product_category STRING,
  product_sub_category STRING,
  indexed_doc STRING
) TBLPROPERTIES (delta.enableChangeDataFeed = true);

COMMENT ON TABLE pdf_product_catalog.products_info.rag_products_combined IS 'Joined + XML-tagged indexed_doc per product (vector index source; CDF enabled for Delta Sync).';
