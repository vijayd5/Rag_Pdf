CREATE TABLE IF NOT EXISTS pdf_product_catalog.products_info.product_docs (
  product_name STRING,
  product_desc STRING
);

COMMENT ON TABLE pdf_product_catalog.products_info.product_docs IS 'PDF-extracted text per product (built by NB1_Rag_Pdf_Reader using PyPDF2 3.0.1).';
