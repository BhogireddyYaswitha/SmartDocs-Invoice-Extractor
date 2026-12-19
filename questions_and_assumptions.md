# SmartDocs Invoice Extractor – Questions & Assumptions

## Questions

1. Should the application support invoice formats other than PDF, such as JPG and PNG?
2. Should line-item details also be stored permanently in the database?
3. Are there specific invoice templates or supplier formats that should receive priority?
4. Should invoices with calculation mismatches always require manual review?
5. Are there specific security or data-retention requirements for supplier invoices?

## Assumptions

1. The application primarily handles supplier invoices in PDF format.
2. Invoices may contain selectable text or scanned images.
3. English is the primary language used in invoices.
4. Invoice details include vendor name, invoice number, invoice date, due date, line items, subtotal, GST, and grand total.
5. The application uses SQLite for storing invoice header details and review status.
6. PyMuPDF is used for text-based PDF extraction, and Tesseract OCR is used for scanned PDFs.
7. OCR and different invoice layouts may require manual correction.
8. An invoice can be approved only when required fields are present and calculation checks pass.
9. Duplicate invoices are identified using vendor name and invoice number.
10. Human review is required when information is missing, extraction is uncertain, or calculations fail.

## Limitations

- OCR may miss or misread some invoice details.
- Different invoice layouts may require manual corrections.
- The current database stores invoice header details and review status, not individual line-item records.
- The application currently accepts PDF uploads only.
