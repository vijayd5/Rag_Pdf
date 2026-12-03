CREATE TABLE IF NOT EXISTS pdf_product_catalog.products_info.rag_cust_policies (
  policy_type STRING,
  policy_details STRING,
  last_updated_date DATE
);

COMMENT ON TABLE pdf_product_catalog.products_info.rag_cust_policies IS 'Customer policies (Cancellation/Exchange/Refund/Warranty/Privacy/Return).';
