# The Invoice That Almost Got Paid: Bhogireddy Yaswitha

## The problem, in my words

City Council Accounts teams receive supplier invoices in different formats, including text-based PDFs and scanned PDFs. Manually checking every invoice takes time and can lead to errors.



The goal is to build a tool that extracts invoice information, validates calculations, identifies duplicate invoices, and supports human review before approval.

## Questions I asked (and the answers), and questions I'd still ask

Questions I'd still ask:

1. Should the application support image formats such as JPG and PNG directly?
2. Should line-item details also be stored permanently in the database?
3. Are there specific supplier invoice formats that should receive priority?
4. What security and data-retention requirements apply to supplier invoices?
5. Should invoices with calculation mismatches always require manual review?

No external answers were provided for these questions, so I documented my implementation assumptions below.

## Assumptions I made

1. PDF is the primary invoice upload format.
2. Invoices may contain selectable text or scanned images.
3. English is the primary invoice language.
4. Important fields include vendor name, invoice number, invoice date, due date, line items, subtotal, GST, and grand total.
5. Duplicate invoices are identified using vendor name and invoice number.
6. An invoice should not be approved if required fields are missing or calculation checks fail.
7. Human review is necessary when extraction is incomplete or uncertain.

## What I built and how to run it

### Application

SmartDocs - Invoice Extractor



Upload, extract, validate and review supplier invoices.

### Technologies used

- Python
- Streamlit
- PyMuPDF
- Tesseract OCR
- Pytesseract
- Pillow
- Pandas
- SQLite

### Features

- PDF invoice upload.
- Text extraction from normal PDFs.
- OCR extraction from scanned PDFs.
- Automatic extraction of invoice header fields.
- Line-item extraction.
- Editable invoice fields and line items.
- Quantity, unit price and amount validation.
- Subtotal and grand total validation.
- Duplicate invoice detection.
- Human review status selection.
- Invoice history using SQLite.

### Setup instructions

1. Clone or download this repository.
2. Open the project folder in VS Code.
3. Create and activate a Python virtual environment:
```
python -m venv venv
.\venv\Scripts\Activate.ps1
```

4. Install dependencies:
```
pip install -r requirements.txt
```

5. Install Tesseract OCR and ensure its executable path is correctly configured in `app.py`.
6. Start the application:
```
streamlit run app.py
```

7. Open the local URL displayed in the terminal, usually `http://localhost:8501`.

### Design choices

- PyMuPDF extracts selectable text from PDFs.
- Tesseract OCR handles scanned PDF pages without selectable text.
- Regex-based extraction identifies invoice fields and line items.
- Pandas supports editable line-item tables.
- SQLite stores invoice header details and review status.
- Validation checks help identify incorrect calculations before approval.

## How I checked it works

I tested the application using five test cases:

1. Normal text-based PDF – extraction and calculation checks passed.
2. Word-converted PDF – manual line-item correction was required.
3. Scanned PDF – OCR extracted invoice details, with manual correction required for one missing item.
4. Duplicate invoice – duplicate detection worked.
5. Incorrect subtotal and grand total – calculation checks correctly failed.

The application successfully demonstrated extraction, validation, duplicate detection, and human review workflows.

## How I used AI tools

I used ChatGPT as a development assistant to help understand the requirements, plan the application, debug issues, improve extraction logic, and prepare project documentation.



I implemented the changes, ran the application locally, tested invoice uploads, checked validation results, and manually corrected extraction errors where necessary.

## What I'd do next with more time

- Improve OCR accuracy for different invoice layouts.
- Support JPG and PNG uploads directly.
- Store individual line items in the database.
- Add confidence scores for extracted fields.
- Improve security and user authentication.
- Deploy the application and add automated tests.

## Demo: \<link to a 3–5 minute video>

Demo video link: https://drive.google.com/file/d/1I9iDa8ckUYoxmeG5OrCb2dpp5-Xs-0Ys/view?usp=drivesdk