CREATE TABLE IF NOT EXISTS pdf_product_catalog.products_info.rag_products (
  product_id STRING,
  product_name STRING,
  products_description STRING,
  product_category STRING,
  product_sub_category STRING
);

COMMENT ON TABLE pdf_product_catalog.products_info.rag_products IS 'Product master uploaded via file UI (25 rows); joins 1:1 to product_docs on exact product_name.';
