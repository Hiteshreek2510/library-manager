"""
Library Management System Package
A comprehensive library book and loan management application
"""

__version__ = '1.0.0'
__author__ = 'Library Management Team'

from .models import Book, Loan, Base
from .database import DatabaseManager
from .views import LibraryView

__all__ = ['Book', 'Loan', 'Base', 'DatabaseManager', 'LibraryView']
