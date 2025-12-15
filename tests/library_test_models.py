"""
Unit Tests for Library Management System - Models
Tests Book and Loan classes
"""
import unittest
import sys
import os
from datetime import datetime

# Add library_app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'library_app'))

from models import Book, Loan, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


class TestBook(unittest.TestCase):
    """Test cases for Book model"""
    
    def setUp(self):
        """Set up test database"""
        self.engine = create_engine('sqlite:///:memory:')
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def tearDown(self):
        """Clean up after tests"""
        self.session.close()
        Base.metadata.drop_all(self.engine)
    
    def test_book_creation(self):
        """Test creating a new book"""
        book = Book(title="Python Basics", author="P. Programmer", isbn="9780123456789")
        self.assertEqual(book.title, "Python Basics")
        self.assertEqual(book.author, "P. Programmer")
        self.assertEqual(book.isbn, "9780123456789")
        self.assertFalse(book.is_loaned)
    
    def test_book_display(self):
        """Test polymorphic display method"""
        book = Book(title="Test Book", author="Test Author", isbn="9781111111111")
        book.book_id = 1
        display = book.display()
        self.assertIn("Test Book", display)
        self.assertIn("Test Author", display)
        self.assertIn("Available", display)
    
    def test_book_display_loaned(self):
        """Test display when book is loaned"""
        book = Book(title="Loaned Book", author="Author", isbn="9782222222222")
        book.book_id = 2
        book.is_loaned = True
        display = book.display()
        self.assertIn("On Loan", display)
    
    def test_book_persistence(self):
        """Test saving and retrieving book from database"""
        book = Book(title="Database Test", author="DB Author", isbn="9783333333333")
        self.session.add(book)
        self.session.commit()
        
        retrieved = self.session.query(Book).filter_by(isbn="9783333333333").first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.title, "Database Test")
        self.assertEqual(retrieved.author, "DB Author")
    
    def test_book_unique_isbn(self):
        """Test that ISBN must be unique"""
        book1 = Book(title="Book 1", author="Author 1", isbn="9784444444444")
        book2 = Book(title="Book 2", author="Author 2", isbn="9784444444444")
        
        self.session.add(book1)
        self.session.commit()
        
        self.session.add(book2)
        with self.assertRaises(Exception):
            self.session.commit()


class TestLoan(unittest.TestCase):
    """Test cases for Loan model"""
    
    def setUp(self):
        """Set up test database"""
        self.engine = create_engine('sqlite:///:memory:')
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        
        # Create a test book
        self.book = Book(title="Test Book", author="Test Author", isbn="9785555555555")
        self.session.add(self.book)
        self.session.commit()
    
    def tearDown(self):
        """Clean up after tests"""
        self.session.close()
        Base.metadata.drop_all(self.engine)
    
    def test_loan_creation(self):
        """Test creating a new loan"""
        loan = Loan(book_id=self.book.book_id, borrower_name="John Doe")
        self.assertEqual(loan.book_id, self.book.book_id)
        self.assertEqual(loan.borrower_name, "John Doe")
        self.assertIsNone(loan.return_date)
        self.assertIsNotNone(loan.loan_date)
    
    def test_loan_date_format(self):
        """Test that loan date is in correct format"""
        loan = Loan(book_id=self.book.book_id, borrower_name="Jane Smith")
        # Check date format YYYY-MM-DD
        try:
            datetime.strptime(loan.loan_date, '%Y-%m-%d')
            date_valid = True
        except ValueError:
            date_valid = False
        self.assertTrue(date_valid)
    
    def test_loan_display(self):
        """Test polymorphic display method"""
        loan = Loan(book_id=self.book.book_id, borrower_name="Alice")
        loan.loan_id = 1
        display = loan.display()
        self.assertIn("Alice", display)
        self.assertIn("Active", display)
    
    def test_mark_returned(self):
        """Test marking a loan as returned"""
        loan = Loan(book_id=self.book.book_id, borrower_name="Bob")
        self.assertIsNone(loan.return_date)
        
        loan.mark_returned()
        self.assertIsNotNone(loan.return_date)
        
        # Verify return date format
        try:
            datetime.strptime(loan.return_date, '%Y-%m-%d')
            date_valid = True
        except ValueError:
            date_valid = False
        self.assertTrue(date_valid)
    
    def test_loan_persistence(self):
        """Test saving and retrieving loan from database"""
        loan = Loan(book_id=self.book.book_id, borrower_name="Charlie")
        self.session.add(loan)
        self.session.commit()
        
        retrieved = self.session.query(Loan).filter_by(borrower_name="Charlie").first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.book_id, self.book.book_id)
    
    def test_loan_book_relationship(self):
        """Test relationship between Loan and Book"""
        loan = Loan(book_id=self.book.book_id, borrower_name="Diana")
        self.session.add(loan)
        self.session.commit()
        
        retrieved_loan = self.session.query(Loan).first()
        self.assertIsNotNone(retrieved_loan.book)
        self.assertEqual(retrieved_loan.book.title, "Test Book")


if __name__ == '__main__':
    unittest.main()
