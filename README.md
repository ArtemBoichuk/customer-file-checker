# Customer file checker

**Status: in progress.** The project is set up, but the checker doesn't work yet.

Banks, brokers and fintechs ask each new customer for documents. An analyst then checks that nothing is missing, expired or contradictory. This tool is being built to help with that check:

1. Read each document into structured fields.
2. Check the fields against the firm's rules.
3. Show what is missing or wrong, and where in the documents it was found.
4. Draft a follow-up message to the customer.

The tool never approves or rejects a customer. A person makes every decision.

## Made-up data only

This repository contains no real customer documents. Every test document is generated, marked SPECIMEN, and uses invented people and companies.

## What comes next

- A generator for made-up customer files: application form, proof of address, payslip and bank statement
- Planted problems with known answers: missing document, expired document, name mismatch and income mismatch
- Reading documents into fields, stored in PostgreSQL
- Rule checks written in ordinary code, not decided by a language model
- A simple review page where a person approves or rejects
- An evaluation that compares the full pipeline with a single prompt

Results will be added here once they come from a real evaluation run.

## Setup

You need Python 3.14. In PowerShell, from the project folder:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Folders

| Folder | Job |
|---|---|
| `src/file_checker/` | Core package: documents and rules in, findings with evidence out |
| `api/` | Lets other apps call the core |
| `app/` | Review page |
| `testdata/` | Generator for made-up files, plus the known answers |
| `evaluation/` | Compares both versions and writes the results table |
| `tests/` | Automated tests |
