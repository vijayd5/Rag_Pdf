CREATE TABLE IF NOT EXISTS pdf_product_catalog.products_info.rag_cust_service (
  customer_id STRING,
  name STRING,
  email STRING,
  phone_number STRING,
  address STRING,
  interaction_id STRING
);

COMMENT ON TABLE pdf_product_catalog.products_info.rag_cust_service IS 'Customer master for service interactions (100 rows).';
