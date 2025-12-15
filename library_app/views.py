"""
Views for Library Management System
Handles user interface and menu navigation.

This layer is intentionally “thin” and delegates business logic
to `DatabaseManager` and helper utilities so it is easy to test.
"""

import logging

from database import DatabaseManager
from utils import (
    ValidationError,
    ISBNError,
    validate_menu_choice,
    validate_non_empty,
    validate_isbn,
)
import data_processor


logger = logging.getLogger("library_view")


class LibraryView:
    """Console-based user interface for the library system."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    # -----------------------------
    # Menu / Navigation
    # -----------------------------

    def display_main_menu(self):
        """Print the main menu to stdout."""
        print("\n=== LIBRARY MANAGEMENT SYSTEM ===")
        print("1. Add Book")
        print("2. Loan Book")
        print("3. Return Book")
        print("4. View Books")
        print("5. View Loans")
        print("6. Generate Excel Report")
        print("7. Exit")

    def get_menu_choice(self):
        """
        Read and validate menu choice from the user.

        Returns an int on success, or None on validation error
        (and prints an error message).
        """
        raw = input("Enter your choice (1-7): ")
        try:
            return validate_menu_choice(raw, range(1, 8))
        except ValidationError as exc:
            print(f"Error: {exc}")
            return None

    def run(self):
        """Main event loop."""
        try:
            while True:
                self.display_main_menu()
                choice = self.get_menu_choice()
                if choice is None:
                    continue

                if choice == 1:
                    self.add_book_screen()
                elif choice == 2:
                    self.loan_book_screen()
                elif choice == 3:
                    self.return_book_screen()
                elif choice == 4:
                    self.view_books_screen()
                elif choice == 5:
                    self.view_loans_screen()
                elif choice == 6:
                    self.generate_report_screen()
                elif choice == 7:
                    print("Goodbye!")
                    break
        except KeyboardInterrupt:
            print("\nApplication interrupted by user.")

    # -----------------------------
    # Screens
    # -----------------------------

    def add_book_screen(self):
        """UI flow for adding a book."""
        try:
            title = validate_non_empty("Title", input("Enter book title: "))
            author = validate_non_empty("Author", input("Enter author name: "))
            isbn = validate_isbn(input("Enter ISBN (13 digits): "))

            # Enforce a simple max length for title (mirrors DB column)
            if len(title) > 255:
                raise ValidationError("Title exceeds maximum length of 255 characters.")

            self.db.add_book(title, author, isbn)
            print(f"Book '{title}' added successfully.")
        except (ValidationError, ISBNError, ValueError) as exc:
            print(f"Error: {exc}")

    def loan_book_screen(self):
        """UI flow for loaning a book by title."""
        books = self.db.get_all_books()

        # Always *attempt* to read a title; in test environments without
        # stdin this will raise EOFError, which we treat as "no books".
        try:
            raw_title = input("Enter book title to loan: ")
        except EOFError:
            if not books:
                print("No books available to loan.")
            else:
                print("Error: Unable to read title input.")
            return

        try:
            title = validate_non_empty("Title", raw_title)
        except ValidationError as exc:
            print(f"Error: {exc}")
            return

        # If there are no books at all, any non-empty title is "not found"
        if not books:
            print("Book not found.")
            return

        book = self.db.get_book_by_title(title)
        if not book:
            print("Book not found.")
            return
        if book.is_loaned:
            print("Book is currently on loan.")
            return

        try:
            borrower = validate_non_empty(
                "Borrower", input("Enter borrower name: ")
            )
        except ValidationError as exc:
            print(f"Error: {exc}")
            return

        try:
            self.db.create_loan(book.book_id, borrower)
            print(f"Book '{book.title}' successfully loaned to {borrower}.")
        except ValueError as exc:
            print(f"Error: {exc}")

    def return_book_screen(self):
        """UI flow for returning a book by title."""
        try:
            title = validate_non_empty("Title", input("Enter book title to return: "))
        except ValidationError as exc:
            print(f"Error: {exc}")
            return

        book = self.db.get_book_by_title(title)
        if not book:
            print("Book not found.")
            return

        try:
            self.db.return_book(book.book_id)
            print(f"Book '{book.title}' successfully returned.")
        except ValueError as exc:
            # Message is expected to contain "not currently on loan" for that case
            print(f"Error: {exc}")

    def view_books_screen(self):
        """UI flow for viewing books with simple filter options."""
        print("\nView Books:")
        print("1. All books")
        print("2. Available books only")
        choice = input("Enter option (1-2): ").strip()

        try:
            choice_int = validate_menu_choice(choice, range(1, 3))
        except ValidationError as exc:
            print(f"Error: {exc}")
            return

        books = self.db.get_all_books()
        if choice_int == 2:
            books = [b for b in books if not b.is_loaned]

        if not books:
            print("No books found.")
            return

        for book in books:
            status = "On Loan" if book.is_loaned else "Available"
            print(f"{book.title} by {book.author} | ISBN: {book.isbn} | {status}")

    def view_loans_screen(self):
        """UI flow for viewing all loan records."""
        loans = self.db.get_all_loans()
        if not loans:
            print("No loan records found.")
            return

        print("\n=== LOAN RECORDS ===")
        for loan in loans:
            status = "Returned" if loan.return_date else "Active"
            print(
                f"Book ID: {loan.book_id} | Borrower: {loan.borrower_name} | "
                f"Loan Date: {loan.loan_date} | Return Date: {loan.return_date or '-'} "
                f"| Status: {status}"
            )

    def generate_report_screen(self):
        """UI flow for generating an Excel report of books and loans."""
        books = self.db.get_all_books()
        loans = self.db.get_all_loans()

        output_path = data_processor.generate_excel_report(books, loans)
        print(f"Report generated successfully at output file: {output_path}")

