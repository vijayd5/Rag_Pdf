-- Agent tool: policy lookup with fuzzy matching + fallback listing
-- NOTE: CREATE OR REPLACE FUNCTION drops EXECUTE grants - re-grant to app SP and redeploy after changes.
CREATE OR REPLACE FUNCTION pdf_product_catalog.products_info.get_return_policy(policy_name STRING)
RETURNS TABLE (policy_type STRING, policy_details STRING, last_updated_date DATE)
RETURN (
  WITH matches AS (
    SELECT policy_type, policy_details, last_updated_date
    FROM pdf_product_catalog.products_info.rag_cust_policies
    WHERE lower(trim(policy_type)) LIKE concat('%', lower(trim(policy_name)), '%')
       OR lower(trim(policy_name)) LIKE concat('%', lower(trim(policy_type)), '%')
  ),
  available AS (
    SELECT string_agg(policy_type, ', ') AS all_policies
    FROM pdf_product_catalog.products_info.rag_cust_policies
  )
  SELECT policy_type, policy_details, last_updated_date FROM matches
  UNION ALL
  SELECT 'No matching policy',
         concat('No policy matching "', policy_name, '" was found. Available policies: ', all_policies),
         CAST(NULL AS DATE)
  FROM available
  WHERE NOT EXISTS (SELECT 1 FROM matches)
);

COMMENT ON FUNCTION pdf_product_catalog.products_info.get_return_policy IS 'Returns policy details for a requested policy (Cancellation, Exchange, Refund, Warranty, Privacy, Return). Matches the name case-insensitively and partially; if no policy matches, returns one row listing all available policies.';
