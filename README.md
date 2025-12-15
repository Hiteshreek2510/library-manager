## Library Management System

A console-based, SQLAlchemy-powered Library Management System with:

- **ORM models** for `Book` and `Loan`
- **Database manager** with context-managed sessions and robust error handling
- **Console views** for all common operations (add / loan / return / view / report)
- **Excel reporting** via `openpyxl`
- **Unit tests** for models, database, and views

### Project Layout

- `library_app/models.py` – SQLAlchemy `Book` and `Loan` models
- `library_app/database.py` – `DatabaseManager` for all DB operations
- `library_app/utils.py` – logging + validation helpers and custom exceptions
- `library_app/data_processor.py` – Excel report generation (`output/library_report.xlsx`)
- `library_app/views.py` – `LibraryView` console UI
- `main.py` – application entry point
- `tests/` – unit tests for models, DB, and views

### Installation

1. Create / activate a virtual environment (recommended).
2. Install dependencies:

```bash
pip install -r requirements.txt
```

### Running the Application

```bash
python main.py
```

### Running Tests

From the project root:

```bash
python -m unittest discover tests -v
```

### Features

- Add books with unique ISBN-13 validation
- Case-insensitive book lookup by title
- Create and return loans with status tracking
- View all or only available books
- View loan records and export them (with books) to an Excel report
- Centralized logging and defensive error handling


