CREATE TABLE IF NOT EXISTS pdf_product_catalog.products_info.rag_cust_service_details (
  customer_id STRING,
  issue_date DATE,
  issue_category STRING,
  issue_description STRING,
  issue_status STRING
);

COMMENT ON TABLE pdf_product_catalog.products_info.rag_cust_service_details IS 'Service interaction details (578 rows; issue_category: service request/product details/delivery & tracking/policy query/upcoming offers).';
