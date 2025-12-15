"""
Database Manager for Library Management System
Handles connection, sessions, and CRUD operations.

This implementation is designed to work seamlessly with the
unit tests in the project (see tests/library_test_database.py).
"""

import logging
from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base, Book, Loan


# Module-level logger so tests can patch `database.logger`
logger = logging.getLogger("library_database")


class DatabaseManager:
    """High-level facade for all database operations."""

    def __init__(self, db_url: str = "sqlite:///library.db"):
        self.engine = create_engine(db_url, echo=False)
        Base.metadata.create_all(self.engine)
        # expire_on_commit=False so returned ORM instances remain usable
        self.Session = sessionmaker(bind=self.engine, expire_on_commit=False)
        logger.info("Database initialized successfully.")

    # -----------------------------
    # Session / Context Management
    # -----------------------------

    @contextmanager
    def get_session(self):
        """
        Context manager that yields a SQLAlchemy session.

        Tests patch this method directly, so all DB work
        should go through it.
        """
        session = self.Session()
        try:
            yield session
            session.commit()
        except Exception as exc:
            session.rollback()
            logger.error(f"Database error: {exc}")
            raise
        finally:
            session.close()

    # Backwards-compatible alias used internally
    session_scope = get_session

    # -----------------------------
    # CRUD Operations - Books
    # -----------------------------

    def add_book(self, title: str, author: str, isbn: str) -> bool:
        """
        Add a new book to the catalogue.

        Returns True on success.
        Raises ValueError if a book with the same ISBN already exists.
        """
        with self.get_session() as session:
            existing = session.query(Book).filter_by(isbn=isbn).first()
            if existing:
                raise ValueError(f"Book with ISBN {isbn} already exists.")

            book = Book(title=title, author=author, isbn=isbn)
            session.add(book)
            logger.info(f"Book added: {title} ({isbn})")
            return True

    def get_all_books(self):
        """Return a list of all books; on failure, return an empty list."""
        try:
            with self.get_session() as session:
                return session.query(Book).all()
        except Exception as exc:  # pragma: no cover - tested via mocking
            logger.error(f"Failed to fetch books: {exc}")
            return []

    def get_book_by_title(self, title: str):
        """Case-insensitive lookup of a book by title."""
        with self.get_session() as session:
            return (
                session.query(Book)
                .filter(Book.title.ilike(title))
                .first()
            )

    def get_book_by_isbn(self, isbn: str):
        """Lookup a book by its ISBN."""
        with self.get_session() as session:
            return session.query(Book).filter_by(isbn=isbn).first()

    # -----------------------------
    # CRUD Operations - Loans
    # -----------------------------

    def create_loan(self, book_id: int, borrower_name: str) -> bool:
        """
        Create a loan for the given book.

        - Raises ValueError if the book does not exist.
        - Raises ValueError if the book is already on loan.
        """
        with self.get_session() as session:
            book = session.query(Book).filter_by(book_id=book_id).first()
            if not book:
                raise ValueError("Book not found.")
            if book.is_loaned:
                raise ValueError("Book is already on loan.")

            book.is_loaned = True
            loan = Loan(book_id=book.book_id, borrower_name=borrower_name)
            session.add(loan)
            logger.info(f"Book loaned: {book.title} to {borrower_name}")
            return True

    def return_book(self, book_id: int) -> bool:
        """
        Mark a book as returned.

        - Raises ValueError if the book does not exist.
        - Raises ValueError if the book is not currently on loan.
        """
        with self.get_session() as session:
            book = session.query(Book).filter_by(book_id=book_id).first()
            if not book:
                raise ValueError("Book not found.")
            if not book.is_loaned:
                raise ValueError("Book is not currently on loan.")

            book.is_loaned = False
            loan = (
                session.query(Loan)
                .filter_by(book_id=book.book_id, return_date=None)
                .first()
            )
            if loan:
                loan.return_date = datetime.now().strftime("%Y-%m-%d")

            logger.info(f"Book returned: {book.title}")
            return True

    def get_all_loans(self):
        """Return all loans in the system."""
        with self.get_session() as session:
            return session.query(Loan).all()

    def get_active_loans(self):
        """Return only loans that have not yet been returned."""
        with self.get_session() as session:
            return session.query(Loan).filter_by(return_date=None).all()
