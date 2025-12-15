"""
Unit Tests for Library Management System - Views
Tests user interaction flows with mocking
"""
import unittest
from unittest.mock import patch, MagicMock
from io import StringIO
import sys
import os

# Add library_app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'library_app'))

from views import LibraryView
from database import DatabaseManager
from models import Book, Loan


class TestLibraryView(unittest.TestCase):
    """Test cases for LibraryView"""
    
    def setUp(self):
        """Set up test environment"""
        self.db = DatabaseManager('sqlite:///:memory:')
        self.view = LibraryView(self.db)
    
    @patch('sys.stdout', new_callable=StringIO)
    def test_display_main_menu(self, mock_stdout):
        """Test main menu display"""
        self.view.display_main_menu()
        output = mock_stdout.getvalue()
        
        self.assertIn("LIBRARY MANAGEMENT SYSTEM", output)
        self.assertIn("Add Book", output)
        self.assertIn("Loan Book", output)
        self.assertIn("Return Book", output)
        self.assertIn("Exit", output)
    
    @patch('builtins.input', return_value='1')
    def test_get_menu_choice_valid(self, mock_input):
        """Test getting valid menu choice"""
        choice = self.view.get_menu_choice()
        self.assertEqual(choice, 1)
    
    @patch('builtins.input', return_value='abc')
    @patch('sys.stdout', new_callable=StringIO)
    def test_get_menu_choice_invalid(self, mock_stdout, mock_input):
        """Test getting invalid menu choice"""
        choice = self.view.get_menu_choice()
        self.assertIsNone(choice)
        output = mock_stdout.getvalue()
        self.assertIn("Error", output)
    
    @patch('builtins.input', side_effect=['Python Book', 'P. Author', '9780123456789'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_add_book_screen_success(self, mock_stdout, mock_input):
        """Test successfully adding a book through UI"""
        self.view.add_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("added successfully", output)
        
        # Verify book was added
        books = self.db.get_all_books()
        self.assertEqual(len(books), 1)
        self.assertEqual(books[0].title, "Python Book")
    
    @patch('builtins.input', side_effect=['', 'Author', '9780123456789'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_add_book_screen_empty_title(self, mock_stdout, mock_input):
        """Test adding book with empty title"""
        self.view.add_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("Error", output)
        self.assertIn("empty", output.lower())
    
    @patch('builtins.input', side_effect=['Book', 'Author', 'invalid-isbn'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_add_book_screen_invalid_isbn(self, mock_stdout, mock_input):
        """Test adding book with invalid ISBN"""
        self.view.add_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("Error", output)
    
    @patch('builtins.input', side_effect=['Test Book', 'John Doe'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_loan_book_screen_success(self, mock_stdout, mock_input):
        """Test successfully loaning a book"""
        # Add a book first
        self.db.add_book("Test Book", "Author", "9781234567890")
        
        self.view.loan_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("successfully loaned", output)
        
        # Verify book is now loaned
        book = self.db.get_book_by_title("Test Book")
        self.assertTrue(book.is_loaned)
    
    @patch('builtins.input', side_effect=['test book', 'Alice'])  # Case insensitive
    @patch('sys.stdout', new_callable=StringIO)
    def test_loan_book_screen_case_insensitive(self, mock_stdout, mock_input):
        """Test loaning book with case-insensitive title"""
        self.db.add_book("Test Book", "Author", "9781234567891")
        
        self.view.loan_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("successfully loaned", output)
    
    @patch('builtins.input', return_value='Nonexistent Book')
    @patch('sys.stdout', new_callable=StringIO)
    def test_loan_book_screen_not_found(self, mock_stdout, mock_input):
        """Test loaning non-existent book"""
        self.view.loan_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("not found", output)
    
    @patch('builtins.input', side_effect=['Already Loaned', 'Bob'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_loan_book_screen_already_loaned(self, mock_stdout, mock_input):
        """Test loaning already loaned book"""
        # Add and loan a book
        self.db.add_book("Already Loaned", "Author", "9781234567892")
        book = self.db.get_book_by_title("Already Loaned")
        self.db.create_loan(book.book_id, "Alice")
        
        self.view.loan_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("currently on loan", output)
    
    @patch('builtins.input', return_value='Return Book')
    @patch('sys.stdout', new_callable=StringIO)
    def test_return_book_screen_success(self, mock_stdout, mock_input):
        """Test successfully returning a book"""
        # Add and loan a book
        self.db.add_book("Return Book", "Author", "9781234567893")
        book = self.db.get_book_by_title("Return Book")
        self.db.create_loan(book.book_id, "Charlie")
        
        self.view.return_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("successfully returned", output)
        
        # Verify book is no longer loaned
        updated_book = self.db.get_book_by_title("Return Book")
        self.assertFalse(updated_book.is_loaned)
    
    @patch('builtins.input', return_value='Not Loaned Book')
    @patch('sys.stdout', new_callable=StringIO)
    def test_return_book_screen_not_loaned(self, mock_stdout, mock_input):
        """Test returning book that's not on loan"""
        # Add book without loaning it
        self.db.add_book("Not Loaned Book", "Author", "9781234567894")
        
        self.view.return_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("not currently on loan", output)
    
    @patch('builtins.input', return_value='1')
    @patch('sys.stdout', new_callable=StringIO)
    def test_view_books_screen_all(self, mock_stdout, mock_input):
        """Test viewing all books"""
        # Add some books
        self.db.add_book("Book 1", "Author 1", "9781234567895")
        self.db.add_book("Book 2", "Author 2", "9781234567896")
        
        self.view.view_books_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("Book 1", output)
        self.assertIn("Book 2", output)
    
    @patch('builtins.input', return_value='2')
    @patch('sys.stdout', new_callable=StringIO)
    def test_view_books_screen_available(self, mock_stdout, mock_input):
        """Test viewing only available books"""
        # Add books, loan one
        self.db.add_book("Available Book", "Author", "9781234567897")
        self.db.add_book("Loaned Book", "Author", "9781234567898")
        book = self.db.get_book_by_title("Loaned Book")
        self.db.create_loan(book.book_id, "Diana")
        
        self.view.view_books_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("Available Book", output)
    
    @patch('sys.stdout', new_callable=StringIO)
    def test_view_loans_screen(self, mock_stdout):
        """Test viewing loan records"""
        # Add and loan books
        self.db.add_book("Loan Test 1", "Author", "9781234567899")
        book = self.db.get_book_by_title("Loan Test 1")
        self.db.create_loan(book.book_id, "Eve")
        
        self.view.view_loans_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("Eve", output)
        self.assertIn("LOAN RECORDS", output)
    
    @patch('sys.stdout', new_callable=StringIO)
    def test_generate_report_screen(self, mock_stdout):
        """Test generating Excel report"""
        # Add some test data
        self.db.add_book("Report Book", "Author", "9781234567800")
        
        self.view.generate_report_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("generated successfully", output)
        self.assertIn("output", output)
    
    @patch('builtins.input', side_effect=['1', '7'])  # Add book menu, then exit
    @patch('sys.stdout', new_callable=StringIO)
    def test_run_with_exit(self, mock_stdout, mock_input):
        """Test main run loop with exit"""
        with patch.object(self.view, 'add_book_screen'):
            self.view.run()
        
        output = mock_stdout.getvalue()
        self.assertIn("Goodbye", output)
    
    @patch('builtins.input', side_effect=KeyboardInterrupt())
    @patch('sys.stdout', new_callable=StringIO)
    def test_run_keyboard_interrupt(self, mock_stdout, mock_input):
        """Test handling keyboard interrupt"""
        self.view.run()
        
        output = mock_stdout.getvalue()
        self.assertIn("interrupted", output.lower())


class TestLibraryViewEdgeCases(unittest.TestCase):
    """Test edge cases for LibraryView"""
    
    def setUp(self):
        """Set up test environment"""
        self.db = DatabaseManager('sqlite:///:memory:')
        self.view = LibraryView(self.db)
    
    @patch('builtins.input', side_effect=['A Very Very Long Title That Exceeds Normal Length' * 10, 'Author', '9780000000001'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_add_book_long_title(self, mock_stdout, mock_input):
        """Test adding book with very long title"""
        self.view.add_book_screen()
        
        output = mock_stdout.getvalue()
        # Should show error for exceeding 255 chars
        self.assertIn("Error", output)
    
    @patch('builtins.input', return_value='')
    @patch('sys.stdout', new_callable=StringIO)
    def test_loan_book_empty_input(self, mock_stdout, mock_input):
        """Test loaning with empty title input"""
        self.view.loan_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("cannot be empty", output)
    
    @patch('sys.stdout', new_callable=StringIO)
    def test_view_loans_no_loans(self, mock_stdout):
        """Test viewing loans when none exist"""
        self.view.view_loans_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("No loan records", output)
    
    @patch('sys.stdout', new_callable=StringIO)
    def test_loan_book_no_available_books(self, mock_stdout):
        """Test loaning when no books are available"""
        self.view.loan_book_screen()
        
        output = mock_stdout.getvalue()
        self.assertIn("No books available", output)


if __name__ == '__main__':
    unittest.main()
