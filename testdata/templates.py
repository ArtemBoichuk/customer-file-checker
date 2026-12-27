"""PDF layouts for the made-up documents. Every page is marked SPECIMEN."""

from datetime import datetime, timedelta
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT = 60
RIGHT = PAGE_WIDTH - 60

EMPLOYER = "Brindlecote Foods"
POWER_COMPANY = "Fernwick Power"
BANK = "Harbour & Pine Bank"


def save_pdf(document_type, fields, path):
    """Draw one document and save it as a PDF."""
    # invariant=1 leaves out the creation time, so the same data gives the same file.
    # pageCompression=0 keeps the page text readable, so a test can look for SPECIMEN.
    page = Canvas(str(path), pagesize=A4, invariant=1, pageCompression=0)
    draw_specimen_mark(page)
    LAYOUTS[document_type](page, fields)
    page.save()


def draw_specimen_mark(page):
    page.saveState()
    page.translate(PAGE_WIDTH / 2, PAGE_HEIGHT / 2)
    page.rotate(50)
    page.setFont("Helvetica-Bold", 110)
    page.setFillColor(colors.HexColor("#EFEFEF"))
    page.drawCentredString(0, -40, "SPECIMEN")
    page.restoreState()

    page.setFont("Helvetica", 9)
    page.setFillColor(colors.HexColor("#A00000"))
    page.drawCentredString(
        PAGE_WIDTH / 2, 40, "SPECIMEN: made-up document. The people and companies are invented."
    )
    page.setFillColor(colors.black)


def draw_heading(page, company, title):
    """Draw the top of the page and return the height where the content starts."""
    page.setFont("Helvetica", 11)
    page.drawString(LEFT, PAGE_HEIGHT - 70, company)
    page.setFont("Helvetica-Bold", 20)
    page.drawString(LEFT, PAGE_HEIGHT - 105, title)
    page.line(LEFT, PAGE_HEIGHT - 118, RIGHT, PAGE_HEIGHT - 118)
    return PAGE_HEIGHT - 150


def draw_rows(page, y, rows):
    """Draw label and value pairs, one per line, and return the next free height."""
    for label, value in rows:
        page.setFont("Helvetica", 11)
        page.drawString(LEFT, y, label)
        page.setFont("Helvetica-Bold", 11)
        page.drawString(LEFT + 210, y, value)
        y -= 24
    return y


def draw_application_form(page, fields):
    y = draw_heading(page, "New customer application", "Application form")
    draw_rows(page, y, [
        ("Full name", fields["full_name"]),
        ("Home address", fields["address"]),
        ("Monthly income after tax", money(fields["stated_net_monthly_income"])),
        ("Date of application", long_date(fields["application_date"])),
    ])


def draw_proof_of_address(page, fields):
    y = draw_heading(page, POWER_COMPANY, "Electricity bill")
    draw_rows(page, y, [
        ("Account holder", fields["full_name"]),
        ("Supply address", fields["address"]),
        ("Date of issue", long_date(fields["issue_date"])),
        ("Amount due", money(Decimal("64.20"))),
    ])


def draw_payslip(page, fields):
    deductions = fields["gross_income"] - fields["net_income"]
    y = draw_heading(page, EMPLOYER, "Payslip")
    draw_rows(page, y, [
        ("Employee", fields["full_name"]),
        ("Pay period", long_month(fields["pay_period"])),
        ("Gross pay", money(fields["gross_income"])),
        ("Tax and social security", "-" + money(deductions)),
        ("Net pay", money(fields["net_income"])),
    ])


def draw_bank_statement(page, fields):
    start, end = fields["period_start"], fields["period_end"]
    y = draw_heading(page, BANK, "Account statement")
    y = draw_rows(page, y, [
        ("Account holder", fields["full_name"]),
        ("Statement period", f"{long_date(start)} to {long_date(end)}"),
    ])

    # The other lines are there so the salary has to be found, not just read.
    transactions = [
        (start + timedelta(days=1), "Rent", "-" + money(Decimal("650.00"))),
        (start + timedelta(days=8), "Groceries", "-" + money(Decimal("84.35"))),
        (start + timedelta(days=15), "Refund, shoe shop", money(Decimal("39.90"))),
        (end - timedelta(days=2), f"Salary, {EMPLOYER}", money(fields["salary_received"])),
    ]
    y -= 20
    page.setFont("Helvetica-Bold", 11)
    page.drawString(LEFT, y, "Date")
    page.drawString(LEFT + 130, y, "Description")
    page.drawRightString(RIGHT, y, "Amount")
    page.line(LEFT, y - 7, RIGHT, y - 7)
    page.setFont("Helvetica", 11)
    for day, description, amount in transactions:
        y -= 24
        page.drawString(LEFT, y, long_date(day))
        page.drawString(LEFT + 130, y, description)
        page.drawRightString(RIGHT, y, amount)


def money(amount):
    return f"€{amount:,.2f}"


def long_date(day):
    return f"{day.day} {day:%B %Y}"


def long_month(year_month):
    """Turn "2026-11" into "November 2026"."""
    return f"{datetime.strptime(year_month, '%Y-%m'):%B %Y}"


LAYOUTS = {
    "application_form": draw_application_form,
    "proof_of_address": draw_proof_of_address,
    "payslip": draw_payslip,
    "bank_statement": draw_bank_statement,
}
