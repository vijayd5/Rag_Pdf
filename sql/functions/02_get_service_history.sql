-- Agent tool: service-interaction history by customer email
-- NOTE: CREATE OR REPLACE FUNCTION drops EXECUTE grants - re-grant to app SP and redeploy after changes.
CREATE OR REPLACE FUNCTION pdf_product_catalog.products_info.get_service_history(user_email STRING)
RETURNS TABLE (issue_category STRING, interaction_count BIGINT, first_interaction_date DATE, last_interaction_date DATE)
RETURN (
  SELECT d.issue_category,
         count(*) AS interaction_count,
         min(d.issue_date) AS first_interaction_date,
         max(d.issue_date) AS last_interaction_date
  FROM pdf_product_catalog.products_info.rag_cust_service AS c
  JOIN pdf_product_catalog.products_info.rag_cust_service_details AS d
    ON c.customer_id = d.customer_id
  WHERE lower(c.email) = lower(trim(user_email))
  GROUP BY d.issue_category
);

COMMENT ON FUNCTION pdf_product_catalog.products_info.get_service_history IS 'Returns the service-interaction history for a customer email, aggregated by issue category. Records service interactions, not individual product returns.';
