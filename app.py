
import streamlit as st
import fitz
import re
import pandas as pd
import math
import sqlite3
import pytesseract
from PIL import Image

st.set_page_config(
    page_title="SmartDocs - Invoice Extractor",
    page_icon="📄",
    layout="wide"
)

DB_NAME = "smartdocs.db"

# Tesseract OCR configuration
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# ---------------- DATABASE FUNCTIONS ----------------

def init_database():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor TEXT NOT NULL,
            invoice_number TEXT NOT NULL,
            invoice_date TEXT,
            due_date TEXT,
            subtotal REAL,
            gst REAL,
            grand_total REAL,
            review_status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(vendor, invoice_number)
        )
    """)
    conn.commit()
    conn.close()


def find_duplicate(vendor, invoice_number):
    conn = sqlite3.connect(DB_NAME)
    result = conn.execute("""
        SELECT id, review_status
        FROM invoices
        WHERE LOWER(TRIM(vendor)) = LOWER(TRIM(?))
        AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
    """, (vendor, invoice_number)).fetchone()
    conn.close()
    return result


def save_invoice(vendor, invoice_number, invoice_date,
                 due_date, subtotal, gst, total, status):
    conn = sqlite3.connect(DB_NAME)
    try:
        conn.execute("""
            INSERT INTO invoices (
                vendor, invoice_number, invoice_date,
                due_date, subtotal, gst, grand_total,
                review_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            vendor, invoice_number, invoice_date,
            due_date, subtotal, gst, total, status
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def update_invoice(record_id, vendor, invoice_number,
                   invoice_date, due_date, subtotal,
                   gst, total, status):
    conn = sqlite3.connect(DB_NAME)
    try:
        conn.execute("""
            UPDATE invoices
            SET vendor = ?, invoice_number = ?,
                invoice_date = ?, due_date = ?,
                subtotal = ?, gst = ?, grand_total = ?,
                review_status = ?
            WHERE id = ?
        """, (
            vendor, invoice_number, invoice_date,
            due_date, subtotal, gst, total,
            status, record_id
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


# ---------------- EXTRACTION FUNCTIONS ----------------

def extract_field(pattern, text):
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def money(value):
    if value is None:
        return None

    try:
        cleaned = str(value).replace(",", "")
        cleaned = cleaned.replace("₹", "").replace("INR", "").strip()
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def extract_amount(label, text):
    pattern = (
        rf"{label}\s*(?:\n\s*)*"
        rf"(?:₹\s*)?([\d,]+\.\d{{2}})"
    )
    return extract_field(pattern, text)


def clean_description(value):
    return re.sub(r"\s+", " ", value).strip(" -|")


def extract_line_items(text):
    items = []
    seen = set()

    text = text.replace("\xa0", " ").replace("\r", "\n")

    # Horizontal table format
    row_pattern = re.compile(
        r"^\s*(.+?)\s+"
        r"(\d+)\s+"
        r"([\d,]+\.\d{2})\s+"
        r"([\d,]+\.\d{2})\s*$"
    )

    excluded_words = [
        "description", "subtotal", "grand total",
        "gst", "tax invoice", "quantity",
        "unit price", "amount", "invoice number"
    ]

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        match = row_pattern.match(line)

        if match:
            description, quantity, price, amount = match.groups()
            description = clean_description(description)

            if any(word in description.lower()
                   for word in excluded_words):
                continue

            item = {
                "Description": description,
                "Quantity": int(quantity),
                "Unit Price": money(price),
                "Amount": money(amount)
            }

            key = (
                item["Description"].lower(),
                item["Quantity"],
                item["Unit Price"],
                item["Amount"]
            )

            if key not in seen:
                items.append(item)
                seen.add(key)

    # Vertical text format
    if not items:
        vertical_pattern = re.compile(
            r"([^\n]+)\n\s*"
            r"(\d+)\s*\n\s*"
            r"([\d,]+\.\d{2})\s*\n\s*"
            r"([\d,]+\.\d{2})",
            re.MULTILINE
        )

        matches = vertical_pattern.findall(text)

        for description, quantity, price, amount in matches:
            description = clean_description(description)

            if any(word in description.lower()
                   for word in excluded_words):
                continue

            item = {
                "Description": description,
                "Quantity": int(quantity),
                "Unit Price": money(price),
                "Amount": money(amount)
            }

            key = (
                item["Description"].lower(),
                item["Quantity"],
                item["Unit Price"],
                item["Amount"]
            )

            if key not in seen:
                items.append(item)
                seen.add(key)

    return items


# ---------------- PDF AND OCR EXTRACTION ----------------

def extract_pdf_text(uploaded_pdf):

    pdf = fitz.open(
        stream=uploaded_pdf,
        filetype="pdf"
    )

    extracted_text = []
    ocr_pages = 0
    text_pages = 0

    for page_number, page in enumerate(pdf, start=1):

        # First try normal PDF text extraction
        page_text = page.get_text("text", sort=True)

        if page_text.strip():

            extracted_text.append(page_text)
            text_pages += 1

        else:
            # If no text exists, use OCR
            pix = page.get_pixmap(
                matrix=fitz.Matrix(2, 2),
                alpha=False
            )

            image = Image.frombytes(
                "RGB",
                (pix.width, pix.height),
                pix.samples
            )

            page_text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

            extracted_text.append(page_text)
            ocr_pages += 1

    pdf.close()

    return (
        "\n".join(extracted_text),
        text_pages,
        ocr_pages
    )


init_database()


# ---------------- APPLICATION ----------------

st.title("📄 SmartDocs - Invoice Extractor")

st.write(
    "Upload, extract, validate and review supplier invoices."
)

uploaded_file = st.file_uploader(
    "Upload Invoice PDF",
    type=["pdf"]
)


if uploaded_file:

    try:

        with st.spinner(
            "Extracting invoice information. Please wait..."
        ):

            text, text_pages, ocr_pages = extract_pdf_text(
                uploaded_file.getvalue()
            )

        st.success("Invoice uploaded successfully!")

        if ocr_pages > 0:
            st.info(
                f"OCR processed {ocr_pages} scanned page(s). "
                f"Normal text extraction processed {text_pages} page(s)."
            )
        else:
            st.success(
                f"Text extraction successful on {text_pages} page(s)."
            )

        with st.expander("View Extracted Invoice Text"):
            st.text_area(
                "PDF Content",
                text,
                height=250
            )

        if text.strip():

            # -------- EXTRACT INVOICE DETAILS --------

            vendor = extract_field(
                r"TAX INVOICE\s*\n\s*([^\n]+)", text
            )

            if not vendor:
                vendor = extract_field(
                    r"Vendor Name:\s*([^\n]+)", text
                )

            invoice_number = extract_field(
                r"Invoice Number:\s*([^\n]+)", text
            )

            invoice_date = extract_field(
                r"Invoice Date:\s*([^\n]+)", text
            )

            due_date = extract_field(
                r"Due Date:\s*([^\n]+)", text
            )

            subtotal_text = extract_amount(
                r"Subtotal", text
            )

            gst_text = extract_amount(
                r"GST\s*\(18%\)", text
            )

            total_text = extract_amount(
                r"Grand Total", text
            )

            # -------- EDITABLE DETAILS --------

            st.subheader("📝 Review and Edit Invoice Details")

            st.caption(
                "Correct extracted information before saving."
            )

            with st.form("invoice_edit_form"):

                col1, col2 = st.columns(2)

                with col1:
                    edited_vendor = st.text_input(
                        "Vendor Name",
                        value=vendor or ""
                    )

                    edited_invoice_number = st.text_input(
                        "Invoice Number",
                        value=invoice_number or ""
                    )

                    edited_invoice_date = st.text_input(
                        "Invoice Date",
                        value=invoice_date or ""
                    )

                    edited_due_date = st.text_input(
                        "Due Date",
                        value=due_date or ""
                    )

                with col2:
                    edited_subtotal = st.text_input(
                        "Subtotal",
                        value=subtotal_text or ""
                    )

                    edited_gst = st.text_input(
                        "GST",
                        value=gst_text or ""
                    )

                    edited_total = st.text_input(
                        "Grand Total",
                        value=total_text or ""
                    )

                submitted = st.form_submit_button(
                    "Save / Update Invoice"
                )

            # -------- REQUIRED FIELD VALIDATION --------

            st.subheader("Required Field Validation")

            edited_fields = {
                "Vendor Name": edited_vendor,
                "Invoice Number": edited_invoice_number,
                "Invoice Date": edited_invoice_date,
                "Due Date": edited_due_date,
                "Subtotal": edited_subtotal,
                "GST": edited_gst,
                "Grand Total": edited_total
            }

            missing_fields = []

            for field, value in edited_fields.items():
                if not value.strip():
                    missing_fields.append(field)
                    st.error(f"{field}: Missing")
                else:
                    st.success(f"{field}: Found")

            fields_complete = len(missing_fields) == 0

            # -------- DUPLICATE DETECTION --------

            st.subheader("Duplicate Invoice Detection")

            duplicate = None

            if edited_vendor.strip() and edited_invoice_number.strip():

                duplicate = find_duplicate(
                    edited_vendor,
                    edited_invoice_number
                )

                if duplicate:
                    st.warning(
                        "Existing invoice record found. "
                        "You can update this record."
                    )
                    st.write(f"Existing Record ID: {duplicate[0]}")
                    st.write(f"Existing Status: {duplicate[1]}")
                else:
                    st.success("No duplicate invoice found.")

            # -------- LINE ITEM EXTRACTION --------

            st.subheader("📦 Line Items")

            items = extract_line_items(text)

            if items:
                st.success(
                    f"{len(items)} line item(s) detected automatically."
                )
                initial_df = pd.DataFrame(items)
            else:
                st.warning(
                    "Automatic line item extraction was unsuccessful. "
                    "Please enter the line items manually for verification."
                )

                initial_df = pd.DataFrame([
                    {
                        "Description": "",
                        "Quantity": 0,
                        "Unit Price": 0.0,
                        "Amount": 0.0
                    }
                ])

            st.caption(
                "Verify extracted values. Edit incorrect values "
                "or add missing rows."
            )

            edited_items_df = st.data_editor(
                initial_df,
                num_rows="dynamic",
                use_container_width=True,
                hide_index=True,
                key="invoice_line_items"
            )

            # -------- LINE ITEM CALCULATIONS --------

            st.subheader("Invoice Calculation Validation")

            valid_items = []
            item_checks = []

            for _, item in edited_items_df.iterrows():

                description = str(
                    item.get("Description", "")
                ).strip()

                if not description:
                    continue

                try:
                    quantity = float(item["Quantity"])
                    price = money(item["Unit Price"])
                    amount = money(item["Amount"])

                    if (
                        quantity <= 0
                        or price is None
                        or amount is None
                    ):
                        raise ValueError("Invalid item values")

                    calculated = quantity * price

                    passed = math.isclose(
                        calculated,
                        amount,
                        abs_tol=0.01
                    )

                    item_checks.append(passed)

                    valid_items.append({
                        "Description": description,
                        "Quantity": quantity,
                        "Unit Price": price,
                        "Amount": amount
                    })

                    st.write(
                        f"{description}: "
                        f"{'PASS' if passed else 'FAIL'}"
                    )

                except (ValueError, TypeError, KeyError):
                    item_checks.append(False)
                    st.error(
                        f"{description}: Invalid quantity or amount."
                    )

            edited_subtotal_value = money(edited_subtotal)
            edited_gst_value = money(edited_gst)
            edited_total_value = money(edited_total)

            if valid_items:

                calculated_subtotal = sum(
                    item["Amount"] for item in valid_items
                )

                subtotal_ok = (
                    edited_subtotal_value is not None
                    and math.isclose(
                        calculated_subtotal,
                        edited_subtotal_value,
                        abs_tol=0.01
                    )
                )

                st.write(
                    f"Subtotal Check: "
                    f"{'PASS' if subtotal_ok else 'FAIL'}"
                )

            else:
                subtotal_ok = False
                st.warning(
                    "No valid line items available for subtotal verification."
                )

            total_ok = (
                edited_subtotal_value is not None
                and edited_gst_value is not None
                and edited_total_value is not None
                and math.isclose(
                    edited_subtotal_value + edited_gst_value,
                    edited_total_value,
                    abs_tol=0.01
                )
            )

            st.write(
                f"Grand Total Check: "
                f"{'PASS' if total_ok else 'FAIL'}"
            )

            calculations_passed = (
                len(valid_items) > 0
                and len(item_checks) > 0
                and all(item_checks)
                and subtotal_ok
                and total_ok
            )

            # -------- OVERALL STATUS --------

            st.subheader("Overall Validation Status")

            if fields_complete and calculations_passed:
                st.success(
                    "All required fields found and calculations passed."
                )
            else:
                st.warning(
                    "Needs Human Review: Missing fields, "
                    "line items or calculation errors."
                )

            # -------- HUMAN REVIEW --------

            st.subheader("Human Review")

            decision = st.selectbox(
                "Select Review Decision",
                [
                    "Pending Review",
                    "Approved",
                    "Needs Further Review"
                ],
                key="review_decision"
            )

            if decision == "Approved":

                if fields_complete and calculations_passed:
                    st.success("Ready to save as Approved.")
                else:
                    st.error(
                        "Approval blocked: Correct missing fields, "
                        "line items or calculation errors first."
                    )

            elif decision == "Needs Further Review":
                st.warning(
                    "Invoice requires further human review."
                )
            else:
                st.info(
                    "Invoice is waiting for human review."
                )

            # -------- SAVE OR UPDATE DATABASE --------

            if submitted:

                if not fields_complete:
                    st.error(
                        "Cannot save: Complete all required fields."
                    )

                elif any(
                    value is None
                    for value in [
                        edited_subtotal_value,
                        edited_gst_value,
                        edited_total_value
                    ]
                ):
                    st.error(
                        "Please enter valid numeric amounts."
                    )

                elif decision == "Approved" and not calculations_passed:
                    st.error(
                        "Approval blocked: Calculation validation failed."
                    )

                elif duplicate:

                    updated = update_invoice(
                        duplicate[0],
                        edited_vendor.strip(),
                        edited_invoice_number.strip(),
                        edited_invoice_date.strip(),
                        edited_due_date.strip(),
                        edited_subtotal_value,
                        edited_gst_value,
                        edited_total_value,
                        decision
                    )

                    if updated:
                        st.success(
                            "Existing invoice record updated successfully!"
                        )
                    else:
                        st.error(
                            "Update failed. Another record may already "
                            "use this vendor and invoice number."
                        )

                else:

                    saved = save_invoice(
                        edited_vendor.strip(),
                        edited_invoice_number.strip(),
                        edited_invoice_date.strip(),
                        edited_due_date.strip(),
                        edited_subtotal_value,
                        edited_gst_value,
                        edited_total_value,
                        decision
                    )

                    if saved:
                        st.success(
                            "New invoice record saved successfully!"
                        )
                    else:
                        st.error(
                            "Could not save invoice. Check for duplicates."
                        )

            # -------- INVOICE HISTORY --------

            st.subheader("Saved Invoice History")

            conn = sqlite3.connect(DB_NAME)

            history = pd.read_sql_query(
                "SELECT * FROM invoices ORDER BY id DESC",
                conn
            )

            conn.close()

            if not history.empty:
                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No invoices saved yet.")

        else:
            st.warning(
                "No text could be extracted from this PDF. "
                "Please check the scan quality and try again."
            )

    except Exception as error:
        st.error(f"Unable to process invoice: {error}")
