"""
Library Management System - Core Models
Defines Book and Loan classes with SQLAlchemy ORM
"""
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class LibraryItem:
    """Base class for polymorphic display"""
    def display(self):
        """Base display method to be overridden"""
        raise NotImplementedError("Subclasses must implement display()")


class Book(Base, LibraryItem):
    """Book model representing a library book"""
    __tablename__ = 'books'
    
    book_id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    author = Column(String(255), nullable=False)
    isbn = Column(String(13), nullable=False, unique=True)
    is_loaned = Column(Boolean, nullable=False, default=False)
    
    # Relationship with loans
    loans = relationship('Loan', back_populates='book', cascade='all, delete-orphan')
    
    def __init__(self, title, author, isbn):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.is_loaned = False
    
    def display(self):
        """Polymorphic display method for Book"""
        status = "On Loan" if self.is_loaned else "Available"
        return f"[{self.book_id}] '{self.title}' by {self.author} (ISBN: {self.isbn}) - {status}"
    
    def __repr__(self):
        return f"<Book(id={self.book_id}, title='{self.title}', isbn='{self.isbn}')>"


class Loan(Base, LibraryItem):
    """Loan model representing a book loan transaction"""
    __tablename__ = 'loans'
    
    loan_id = Column(Integer, primary_key=True, autoincrement=True)
    book_id = Column(Integer, ForeignKey('books.book_id'), nullable=False)
    borrower_name = Column(String(100), nullable=False)
    loan_date = Column(Text, nullable=False)
    return_date = Column(Text, nullable=True)
    
    # Relationship with book
    book = relationship('Book', back_populates='loans')
    
    def __init__(self, book_id, borrower_name):
        self.book_id = book_id
        self.borrower_name = borrower_name
        self.loan_date = datetime.now().strftime('%Y-%m-%d')
        self.return_date = None
    
    def display(self):
        """Polymorphic display method for Loan"""
        status = f"Returned on {self.return_date}" if self.return_date else "Active"
        return f"[Loan {self.loan_id}] Book ID: {self.book_id}, Borrower: {self.borrower_name}, Date: {self.loan_date} - {status}"
    
    def mark_returned(self):
        """Mark the loan as returned"""
        self.return_date = datetime.now().strftime('%Y-%m-%d')
    
    def __repr__(self):
        return f"<Loan(id={self.loan_id}, book_id={self.book_id}, borrower='{self.borrower_name}')>"
