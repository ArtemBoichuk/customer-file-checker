"""Generate made-up customer files, with each known answer saved separately.

Run from the project folder: python testdata/generate.py
"""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from file_checker.fields import DOCUMENT_FIELDS
from templates import save_pdf

FILES_DIR = Path(__file__).parent / "files"
ANSWERS_DIR = Path(__file__).parent / "answers"

# The facts about one invented customer. Money uses Decimal, because ordinary
# Python decimals (floats) can't store every cent exactly.
ELENA = {
    "full_name": "Elena Marsh",
    "address": "14 Harbour Lane, Fernwick",
    "application_date": date(2026, 12, 14),
    "bill_date": date(2026, 11, 20),
    "pay_period": "2026-11",
    "month_start": date(2026, 11, 1),
    "month_end": date(2026, 11, 30),
    "gross_income": Decimal("2300.00"),
    "net_income": Decimal("1800.00"),
}


def build_documents(customer):
    """Turn one customer's facts into the field values printed on each document."""
    documents = {}

    documents["application_form"] = {
        "full_name": customer["full_name"],
        "address": customer["address"],
        "application_date": customer["application_date"],
        "stated_net_monthly_income": customer["net_income"],
    }

    documents["proof_of_address"] = {
        "full_name": customer["full_name"],
        "address": customer["address"],
        "issue_date": customer["bill_date"],
    }

    documents["payslip"] = {
        "full_name": customer["full_name"],
        "pay_period": customer["pay_period"],
        "gross_income": customer["gross_income"],
        "net_income": customer["net_income"],
    }

    documents["bank_statement"] = {
        "full_name": customer["full_name"],
        "period_start": customer["month_start"],
        "period_end": customer["month_end"],
        "salary_received": customer["net_income"],
    }

    return documents


def check_complete(documents):
    """Stop with a clear message if a document or a field is missing or misspelled."""
    for document_type, field_names in DOCUMENT_FIELDS.items():
        if document_type not in documents:
            raise ValueError(f"{document_type}: this document is missing")
        found, expected = set(documents[document_type]), set(field_names)
        if found != expected:
            raise ValueError(
                f"{document_type}: missing fields {sorted(expected - found)}, "
                f"unknown fields {sorted(found - expected)}"
            )


def write_customer_file(file_id, documents, problems, files_dir=FILES_DIR, answers_dir=ANSWERS_DIR):
    """Save the PDFs in one folder and the known answer in another."""
    folder = files_dir / file_id
    folder.mkdir(parents=True, exist_ok=True)
    for document_type, fields in documents.items():
        save_pdf(document_type, fields, folder / f"{document_type}.pdf")

    answers_dir.mkdir(parents=True, exist_ok=True)
    answer = {"file_id": file_id, "problems": problems, "documents": documents}
    # default=str writes dates and Decimals as text, which JSON can store.
    text = json.dumps(answer, indent=2, default=str)
    (answers_dir / f"{file_id}.json").write_text(text + "\n", encoding="utf-8")


def main():
    documents = build_documents(ELENA)
    check_complete(documents)
    write_customer_file("file-001", documents, problems=[])
    print(f"Wrote file-001 to {FILES_DIR} and its known answer to {ANSWERS_DIR}")


if __name__ == "__main__":
    main()
