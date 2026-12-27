"""The document types a customer file needs, and the fields read from each one."""

DOCUMENT_FIELDS = {
    "application_form": (
        "full_name",
        "address",
        "application_date",
        "stated_net_monthly_income",
    ),
    "proof_of_address": ("full_name", "address", "issue_date"),
    "payslip": ("full_name", "pay_period", "gross_income", "net_income"),
    "bank_statement": ("full_name", "period_start", "period_end", "salary_received"),
}
