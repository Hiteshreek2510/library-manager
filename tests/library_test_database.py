"""
Unit Tests for Library Management System - Database Operations
Tests DatabaseManager with mocking
"""
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add library_app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'library_app'))

from database import DatabaseManager
from models import Book, Loan


class TestDatabaseManager(unittest.TestCase):
    """Test cases for DatabaseManager"""
    
    def setUp(self):
        """Set up test database"""
        self.db = DatabaseManager('sqlite:///:memory:')
    
    def test_add_book_success(self):
        """Test successfully adding a book"""
        result = self.db.add_book("Python Guide", "P. Author", "9780111111111")
        self.assertTrue(result)
        
        # Verify book was added
        books = self.db.get_all_books()
        self.assertEqual(len(books), 1)
        self.assertEqual(books[0].title, "Python Guide")
    
    def test_add_book_duplicate_isbn(self):
        """Test adding book with duplicate ISBN"""
        self.db.add_book("Book 1", "Author 1", "9780222222222")
        
        with self.assertRaises(ValueError) as context:
            self.db.add_book("Book 2", "Author 2", "9780222222222")
        
        self.assertIn("already exists", str(context.exception))
    
    def test_get_all_books_empty(self):
        """Test getting books from empty database"""
        books = self.db.get_all_books()
        self.assertEqual(len(books), 0)
    
    def test_get_all_books_multiple(self):
        """Test getting multiple books"""
        self.db.add_book("Book 1", "Author 1", "9780333333333")
        self.db.add_book("Book 2", "Author 2", "9780444444444")
        self.db.add_book("Book 3", "Author 3", "9780555555555")
        
        books = self.db.get_all_books()
        self.assertEqual(len(books), 3)
    
    def test_get_book_by_title_case_insensitive(self):
        """Test getting book by title (case insensitive)"""
        self.db.add_book("Python Basics", "P. Author", "9780666666666")
        
        book1 = self.db.get_book_by_title("python basics")
        book2 = self.db.get_book_by_title("PYTHON BASICS")
        book3 = self.db.get_book_by_title("Python Basics")
        
        self.assertIsNotNone(book1)
        self.assertIsNotNone(book2)
        self.assertIsNotNone(book3)
        self.assertEqual(book1.title, "Python Basics")
    
    def test_get_book_by_title_not_found(self):
        """Test getting non-existent book"""
        book = self.db.get_book_by_title("Nonexistent Book")
        self.assertIsNone(book)
    
    def test_get_book_by_isbn(self):
        """Test getting book by ISBN"""
        self.db.add_book("Test Book", "Test Author", "9780777777777")
        
        book = self.db.get_book_by_isbn("9780777777777")
        self.assertIsNotNone(book)
        self.assertEqual(book.isbn, "9780777777777")
    
    def test_create_loan_success(self):
        """Test successfully creating a loan"""
        self.db.add_book("Loan Test", "Author", "9780888888888")
        book = self.db.get_book_by_isbn("9780888888888")
        
        result = self.db.create_loan(book.book_id, "John Doe")
        self.assertTrue(result)
        
        # Verify book status changed
        updated_book = self.db.get_book_by_isbn("9780888888888")
        self.assertTrue(updated_book.is_loaned)
    
    def test_create_loan_already_loaned(self):
        """Test creating loan for already loaned book"""
        self.db.add_book("Already Loaned", "Author", "9780999999999")
        book = self.db.get_book_by_isbn("9780999999999")
        
        self.db.create_loan(book.book_id, "Alice")
        
        with self.assertRaises(ValueError) as context:
            self.db.create_loan(book.book_id, "Bob")
        
        self.assertIn("already on loan", str(context.exception))
    
    def test_create_loan_book_not_found(self):
        """Test creating loan for non-existent book"""
        with self.assertRaises(ValueError) as context:
            self.db.create_loan(99999, "Charlie")
        
        self.assertIn("not found", str(context.exception))
    
    def test_return_book_success(self):
        """Test successfully returning a book"""
        self.db.add_book("Return Test", "Author", "9781000000000")
        book = self.db.get_book_by_isbn("9781000000000")
        
        # Loan the book
        self.db.create_loan(book.book_id, "Diana")
        
        # Return the book
        result = self.db.return_book(book.book_id)
        self.assertTrue(result)
        
        # Verify book status changed
        updated_book = self.db.get_book_by_isbn("9781000000000")
        self.assertFalse(updated_book.is_loaned)
    
    def test_return_book_not_loaned(self):
        """Test returning book that's not on loan"""
        self.db.add_book("Not Loaned", "Author", "9781111111110")
        book = self.db.get_book_by_isbn("9781111111110")
        
        with self.assertRaises(ValueError) as context:
            self.db.return_book(book.book_id)
        
        self.assertIn("not currently on loan", str(context.exception))
    
    def test_return_book_not_found(self):
        """Test returning non-existent book"""
        with self.assertRaises(ValueError) as context:
            self.db.return_book(99999)
        
        self.assertIn("not found", str(context.exception))
    
    def test_get_all_loans(self):
        """Test getting all loans"""
        self.db.add_book("Book 1", "Author", "9781222222220")
        self.db.add_book("Book 2", "Author", "9781333333330")
        
        book1 = self.db.get_book_by_isbn("9781222222220")
        book2 = self.db.get_book_by_isbn("9781333333330")
        
        self.db.create_loan(book1.book_id, "Alice")
        self.db.create_loan(book2.book_id, "Bob")
        
        loans = self.db.get_all_loans()
        self.assertEqual(len(loans), 2)
    
    def test_get_active_loans(self):
        """Test getting only active loans"""
        self.db.add_book("Book 1", "Author", "9781444444440")
        self.db.add_book("Book 2", "Author", "9781555555550")
        
        book1 = self.db.get_book_by_isbn("9781444444440")
        book2 = self.db.get_book_by_isbn("9781555555550")
        
        # Create two loans
        self.db.create_loan(book1.book_id, "Charlie")
        self.db.create_loan(book2.book_id, "Diana")
        
        # Return one
        self.db.return_book(book1.book_id)
        
        active_loans = self.db.get_active_loans()
        self.assertEqual(len(active_loans), 1)
        self.assertEqual(active_loans[0].borrower_name, "Diana")
    
    @patch('database.logger')
    def test_logging_on_add_book(self, mock_logger):
        """Test that logging occurs when adding a book"""
        self.db.add_book("Log Test", "Author", "9781666666660")
        
        # Verify logger was called
        self.assertTrue(mock_logger.info.called or mock_logger.debug.called)
    
    @patch('database.sessionmaker')
    def test_database_error_handling(self, mock_sessionmaker):
        """Test error handling for database failures"""
        # Mock a database error
        mock_session = MagicMock()
        mock_session.query.side_effect = Exception("Database connection failed")
        mock_sessionmaker.return_value = lambda: mock_session
        
        # This should handle the error gracefully
        result = self.db.get_all_books()
        self.assertEqual(result, [])


class TestDatabaseManagerWithMocks(unittest.TestCase):
    """Test DatabaseManager with extensive mocking"""
    
    @patch('database.create_engine')
    @patch('database.sessionmaker')
    def test_database_initialization(self, mock_sessionmaker, mock_create_engine):
        """Test database initialization with mocks"""
        mock_engine = MagicMock()
        mock_create_engine.return_value = mock_engine
        
        db = DatabaseManager('sqlite:///test.db')
        
        mock_create_engine.assert_called_once_with('sqlite:///test.db', echo=False)
        mock_sessionmaker.assert_called_once()
    
    @patch('database.DatabaseManager.get_session')
    def test_add_book_with_mock_session(self, mock_get_session):
        """Test adding book with mocked session"""
        mock_session = MagicMock()
        mock_get_session.return_value.__enter__.return_value = mock_session
        
        db = DatabaseManager('sqlite:///:memory:')
        
        # Mock the query to return None (no existing book)
        mock_session.query.return_value.filter_by.return_value.first.return_value = None
        
        result = db.add_book("Mock Book", "Mock Author", "9781777777770")
        
        self.assertTrue(result)
        mock_session.add.assert_called_once()


if __name__ == '__main__':
    unittest.main()
