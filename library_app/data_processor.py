"""
Data processing and reporting utilities for the Library Management System.

Responsible for:
- Transforming ORM objects into plain data structures
- Generating Excel reports using openpyxl
"""

from pathlib import Path
from typing import Iterable

from openpyxl import Workbook
from openpyxl.styles import Font


def _books_to_rows(books: Iterable) -> list[list]:
    """Convert Book ORM objects to table rows."""
    rows = []
    for book in books:
        rows.append(
            [
                book.book_id,
                book.title,
                book.author,
                book.isbn,
                "Yes" if getattr(book, "is_loaned", False) else "No",
            ]
        )
    return rows


def _loans_to_rows(loans: Iterable) -> list[list]:
    """Convert Loan ORM objects to table rows."""
    rows = []
    for loan in loans:
        rows.append(
            [
                loan.loan_id,
                loan.book_id,
                loan.borrower_name,
                loan.loan_date,
                loan.return_date or "",
            ]
        )
    return rows


def generate_excel_report(books: Iterable, loans: Iterable) -> str:
    """
    Generate an Excel report summarizing books and loans.

    Returns the path to the generated file as a string.
    """
    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "library_report.xlsx"

    wb = Workbook()

    # Books sheet
    ws_books = wb.active
    ws_books.title = "Books"
    headers_books = ["ID", "Title", "Author", "ISBN", "On Loan"]
    ws_books.append(headers_books)
    for row in _books_to_rows(books):
        ws_books.append(row)

    # Loans sheet
    ws_loans = wb.create_sheet("Loans")
    headers_loans = ["Loan ID", "Book ID", "Borrower", "Loan Date", "Return Date"]
    ws_loans.append(headers_loans)
    for row in _loans_to_rows(loans):
        ws_loans.append(row)

    # Simple header styling
    bold_font = Font(bold=True)
    for cell in ws_books[1]:
        cell.font = bold_font
    for cell in ws_loans[1]:
        cell.font = bold_font

    wb.save(output_path)
    return str(output_path)


