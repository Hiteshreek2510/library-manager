"""
Utility functions for Library Management System
Includes:
- Logging setup
- Input validation
- ISBN validation
- Custom exceptions
- Helper utilities
"""

import logging
import re
from typing import Iterable


# -----------------------------
# Custom Exceptions
# -----------------------------


class ValidationError(Exception):
    """Raised when user input fails validation."""

    pass


class ISBNError(Exception):
    """Raised when ISBN is invalid."""

    pass


# -----------------------------
# Logging Setup
# -----------------------------


def setup_logging(log_file: str = "library.log") -> logging.Logger:
    """
    Configure application-wide logging.

    Returns a configured logger instance so callers (like main.py)
    can log fatal errors. Multiple calls are safe and will not
    duplicate handlers.
    """
    logger = logging.getLogger("library_app")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    logger.info("Logging initialized successfully.")
    return logger


# -----------------------------
# Validation Helpers
# -----------------------------


def validate_non_empty(field_name: str, value: str) -> str:
    """Ensure a field is not empty."""
    if not value or not value.strip():
        raise ValidationError(f"{field_name} cannot be empty.")
    return value.strip()


def validate_isbn(isbn: str) -> str:
    """
    Validate ISBN-13 format.
    Accepts digits or hyphenated formats.
    """
    cleaned = isbn.replace("-", "").strip()

    if not re.fullmatch(r"\d{13}", cleaned):
        raise ISBNError("ISBN must be exactly 13 digits.")

    return cleaned


def validate_menu_choice(choice: str, valid_range: Iterable[int]) -> int:
    """Validate menu input is a number within allowed range."""
    if not choice.isdigit():
        raise ValidationError("Menu choice must be a number.")

    num = int(choice)
    if num not in valid_range:
        raise ValidationError("Invalid menu option selected.")

    return num


# -----------------------------
# Helper Utilities
# -----------------------------


def safe_input(prompt: str) -> str:
    """
    Wrapper around input() to ensure clean, trimmed input.
    """
    try:
        return input(prompt).strip()
    except Exception as exc:  # pragma: no cover - very defensive
        raise ValidationError("Unexpected input error occurred.") from exc


def confirm_action(message: str) -> bool:
    """
    Ask user for yes/no confirmation.
    """
    response = input(f"{message} (y/n): ").strip().lower()
    return response == "y"

