# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is a Django-based store transaction management system with PIN-based authentication, featuring both web interface and REST API access. The system manages three types of transactions: Apes/ATM, Forex, and Transfer transactions, with comprehensive export capabilities.

## Development Commands

### Environment Setup
```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Database setup
python manage.py migrate
```

### User Management
```bash
# Create superuser with PIN authentication
python manage.py create_pin_user --pin 1234 --superuser

# Create regular user
python manage.py create_pin_user --pin 5678
```

### Development Server
```bash
# Run development server
python manage.py runserver

# Run with specific host/port
python manage.py runserver 0.0.0.0:8000
```

### Database Operations
```bash
# Make migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Django shell for debugging
python manage.py shell
```

### Testing
```bash
# Run tests for specific app
python manage.py test transactions
python manage.py test authentication

# Run all tests
python manage.py test

# Run single test
python manage.py test transactions.tests.TransactionModelTest
```

### Static Files (Production)
```bash
# Collect static files
python manage.py collectstatic
```

## Architecture Overview

### Core Applications

**authentication/** - Custom PIN-based authentication system
- `models.py` - PINUser model extending AbstractBaseUser
- `backends.py` - Custom authentication backends (PINAuthentication, SessionPINAuthentication)
- `management/commands/create_pin_user.py` - Management command for user creation

**transactions/** - Transaction management functionality
- `models.py` - Transaction model with three categories (APES, FOREX, TRANSFER)
- `views.py` - Web views and API ViewSets for CRUD operations
- `serializers.py` - DRF serializers for API endpoints
- `utils.py` - Export utilities for Excel/PDF generation
- `urls.py` - URL routing for both web and API endpoints

**store_manager/** - Main Django project configuration
- `settings.py` - Django configuration with custom user model
- `urls.py` - Root URL configuration

### Authentication System

The system uses a unique PIN-based authentication instead of traditional username/password:

- **PINUser Model**: Custom user model with 4-6 digit PINs
- **Dual Authentication**: 
  - Web interface uses session-based authentication (`SessionPINAuthentication`)
  - API uses header-based authentication (`PINAuthentication`)
- **Management Command**: `create_pin_user` for creating users from command line

### Transaction Management

**Transaction Types:**
- `APES` - Stock investments, ATM transactions, trading activities
- `FOREX` - Foreign exchange trading
- `TRANSFER` - Fund transfers, deposits, withdrawals

**Key Features:**
- User-isolated transactions (each user sees only their data)
- Timestamp tracking with timezone support
- Rich text remarks/descriptions
- Decimal precision for monetary amounts
- Database indexing for performance

### Export System

**Utilities in `transactions/utils.py`:**
- `export_to_excel()` - Creates formatted XLSX files using openpyxl
- `export_to_pdf()` - Generates styled PDF reports using ReportLab

**Export Features:**
- Professional styling and formatting
- Summary information and metadata
- Auto-sized columns and responsive layouts
- Timestamped filenames

### URL Structure

**Web Interface:**
- `/` - Login page
- `/transactions/` - Transaction list view
- `/transactions/create/` - Add new transaction
- `/transactions/edit/<id>/` - Edit existing transaction
- `/transactions/delete/<id>/` - Delete transaction
- `/transactions/daily-totals/` - Daily category totals (AJAX)

**API Endpoints:**
- `/api/auth/login/` - PIN authentication
- `/api/transactions/` - CRUD operations
- `/api/transactions/export_excel/` - Excel export
- `/api/transactions/export_pdf/` - PDF export

### Frontend Technology

**Templates Structure:**
- `base.html` - Common layout with Bootstrap 5
- `authentication/login.html` - PIN login form
- `transactions/list.html` - Transaction listing with export options
- `transactions/create.html` - Transaction creation form
- `transactions/edit.html` - Transaction editing form

**Key UI Features:**
- Bootstrap 5 responsive design
- Form validation with real-time feedback
- Modal dialogs for confirmations and daily totals
- AJAX functionality for daily category summaries
- Progress indicators and loading states

## Development Guidelines

### Adding New Transaction Types

1. Update `TRANSACTION_TYPES` in `transactions/models.py`
2. Create migration: `python manage.py makemigrations`
3. Apply migration: `python manage.py migrate` 
4. Update template forms to include new options
5. Update badge styling in list templates

### Extending Export Functionality

**Excel Exports:**
- Modify `export_to_excel()` in `transactions/utils.py`
- Use openpyxl for styling and formatting
- Consider memory usage for large datasets

**PDF Exports:**
- Modify `export_to_pdf()` in `transactions/utils.py`
- Use ReportLab for layout and styling
- Test with various data sizes

### API Development

**Adding New Endpoints:**
1. Create view in `transactions/views.py`
2. Add URL pattern in `transactions/urls.py`
3. Create serializer if needed in `serializers.py`
4. Ensure proper authentication and permissions

### Database Considerations

**Performance:**
- Transactions are indexed by type, timestamp, and user
- Use `select_related()` and `prefetch_related()` for complex queries
- Consider pagination for large datasets

**Migrations:**
- Always backup before applying migrations in production
- Test migrations on development data first
- Use `python manage.py sqlmigrate` to review SQL

### Security Notes

- PIN authentication provides unique access control
- CSRF protection enabled for all forms
- SQL injection protection through Django ORM
- Session security with configurable timeouts
- Input validation on both frontend and backend

## Troubleshooting

### Common Issues

**Import Errors:**
- Verify virtual environment is activated
- Check all dependencies in requirements.txt are installed

**Database Issues:**
- Run migrations after model changes
- Check database file permissions (SQLite)
- Verify database connection in settings.py

**Authentication Problems:**
- Ensure PIN users are created with correct format (4-6 digits)
- Check session configuration in settings
- Verify CSRF tokens in forms

### Debug Mode
Set `DEBUG = True` in settings.py for development (never in production).

### Performance Monitoring
- Use Django Debug Toolbar for development
- Monitor query counts and execution time
- Consider database connection pooling for production
