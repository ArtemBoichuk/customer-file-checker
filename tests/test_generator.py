"""Checks that the generator makes a complete customer file with no problems in it."""

import json
from datetime import timedelta

import pytest
from file_checker.fields import DOCUMENT_FIELDS
from generate import ELENA, build_documents, check_complete, write_customer_file


@pytest.fixture
def documents():
    built = build_documents(ELENA)
    check_complete(built)
    return built


def test_name_is_the_same_on_every_document(documents):
    assert {fields["full_name"] for fields in documents.values()} == {"Elena Marsh"}


def test_proof_of_address_is_recent(documents):
    applied = documents["application_form"]["application_date"]
    issued = documents["proof_of_address"]["issue_date"]
    assert timedelta(0) <= applied - issued < timedelta(days=90)


def test_income_agrees_across_documents(documents):
    stated = documents["application_form"]["stated_net_monthly_income"]
    paid = documents["payslip"]["net_income"]
    received = documents["bank_statement"]["salary_received"]
    assert stated == paid == received
    assert documents["payslip"]["gross_income"] > paid


def test_bank_statement_covers_the_pay_period(documents):
    statement = documents["bank_statement"]
    pay_period = documents["payslip"]["pay_period"]
    assert f"{statement['period_start']:%Y-%m}" == pay_period
    assert f"{statement['period_end']:%Y-%m}" == pay_period
    assert statement["period_start"] < statement["period_end"]


def test_saved_file_is_complete_marked_and_repeatable(documents, tmp_path):
    for run in ("first", "second"):
        write_customer_file("file-001", documents, [], tmp_path / run, tmp_path / f"{run}-answers")

    first = {p.name: p.read_bytes() for p in (tmp_path / "first" / "file-001").iterdir()}
    second = {p.name: p.read_bytes() for p in (tmp_path / "second" / "file-001").iterdir()}
    assert set(first) == {f"{document_type}.pdf" for document_type in DOCUMENT_FIELDS}
    assert all(b"SPECIMEN" in content for content in first.values())
    assert first == second


def test_known_answer_is_kept_apart_from_the_documents(documents, tmp_path):
    write_customer_file("file-001", documents, [], tmp_path / "files", tmp_path / "answers")

    answer = json.loads((tmp_path / "answers" / "file-001.json").read_text(encoding="utf-8"))
    assert answer["problems"] == []
    assert answer["documents"]["payslip"]["net_income"] == "1800.00"
    assert not list((tmp_path / "files").rglob("*.json"))
