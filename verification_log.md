# SmartDocs Invoice Extractor – Verification Log

## Test Case 1: Normal Text-Based PDF

- Test File: sample_supplier_invoice.pdf
- Test Type: Normal PDF
- Vendor: BluePeak Office Supplies Pvt. Ltd.
- Invoice Number: BP-2026-1048
- Text Extraction: PASS
- Required Field Validation: PASS
- Line Item Extraction: PASS
- Subtotal Validation: PASS
- Grand Total Validation: PASS
- Result: Successfully extracted invoice details and passed all calculation checks.

## Test Case 2: Word-Converted PDF

- Test File: Word-converted invoice PDF
- Test Type: Different PDF layout
- Invoice Number: BP-2026-1049
- Text Extraction: PASS
- Header Field Extraction: PASS
- Automatic Line Item Extraction: PARTIAL
- Manual Line Item Correction: PASS
- Subtotal Validation: PASS
- Grand Total Validation: PASS
- Result: The different table layout required manual line-item correction. All validation checks passed after correction.


## Test Case 3: Scanned PDF Using OCR

- Test File: scanned_invoice.pdf
- Test Type: Image-based scanned PDF
- OCR Processing: PASS
- Required Field Extraction: PASS
- Automatic Line Item Extraction: PARTIAL
- Manual Correction of Missing USB Keyboard: PASS
- Subtotal Validation: PASS
- Grand Total Validation: PASS
- Overall Validation: PASS
- Result: OCR extracted invoice details, but one line item was missed. Manual correction completed the invoice and all checks passed.

## Test Case 4: Duplicate Invoice Detection

- Test Type: Duplicate upload
- Invoice Number: BP-2026-1048
- Duplicate Detection: PASS
- Database Duplicate Prevention: PASS
- Result: When the same vendor and invoice number were uploaded again, the application detected the existing invoice instead of creating a duplicate record.

## Test Case 5: Incorrect Subtotal and Grand Total

- Test File: sample_supplier_invoice.pdf
- Test Type: Calculation mismatch
- Original Subtotal: 15000.00
- Modified Subtotal: 14000.00
- Subtotal Check: FAIL
- Grand Total Check: FAIL
- Result: The application detected incorrect invoice calculations and flagged the invoice for human review.

## Overall Verification Summary

- Total Test Cases: 5
- Successful Test Cases: 5
- Normal PDF extraction: Verified
- Word-converted PDF handling: Verified
- Scanned PDF OCR: Verified
- Duplicate detection: Verified
- Calculation mismatch detection: Verified
- Manual correction: Verified

Note: OCR and different PDF layouts may require manual correction. The application uses validation checks to prevent incorrect invoices from being approved automatically.