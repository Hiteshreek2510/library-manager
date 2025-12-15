"""
Library Management System - Main Entry Point
Console-based application for managing library books and loans
"""
import sys
import os

# Add library_app to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'library_app'))

from library_app.utils import setup_logging
from library_app.database import DatabaseManager
from library_app.views import LibraryView


def main():
    """Main application entry point."""
    # Setup logging
    logger = setup_logging("library.log")

    try:
        # Initialize database
        db_manager = DatabaseManager("sqlite:///library.db")

        # Initialize view and run application
        view = LibraryView(db_manager)
        view.run()

    except Exception as exc:  # pragma: no cover - defensive top-level guard
        logger.critical(f"Fatal error: {exc}")
        print(f"\n✗ Critical Error: {exc}")
        print("Please check library.log for details.")
        sys.exit(1)


if __name__ == '__main__':
    main()
