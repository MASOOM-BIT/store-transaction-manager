# Store Transaction Manager

A Django-based transaction management system for stores with PIN-based authentication, built with Django REST Framework and Bootstrap UI.

## Features

### 🔐 Authentication
- **PIN-based Authentication**: No usernames required, just 4-6 digit PINs
- **Session Management**: Secure session handling for web interface
- **API Authentication**: REST API access with PIN authentication

### 📊 Transaction Management
- **CRUD Operations**: Create, Read, Update, Delete transactions
- **Transaction Types**: Support for Apes, Forex, and Transfer transactions
- **Data Points**: Transaction type, remark, amount, and timestamp tracking
- **Web Interface**: Bootstrap-powered responsive UI
- **REST API**: Full API access for programmatic integration

### 📄 Export & Reporting
- **Excel Export**: Export transaction data to XLSX format
- **PDF Export**: Generate PDF reports with professional styling
- **Data Filtering**: Export filtered transaction sets
- **Report Formatting**: Styled reports with summaries and metadata

### 🎨 User Interface
- **Bootstrap 5**: Modern, responsive design
- **Mobile Friendly**: Works on all device sizes
- **Interactive Elements**: Tooltips, modals, and real-time validation
- **Professional Styling**: Clean, store-appropriate interface

## Technology Stack

- **Backend**: Django 4.2.7, Django REST Framework 3.14.0
- **Database**: SQLite (easily switchable to PostgreSQL/MySQL)
- **Frontend**: Bootstrap 5, HTML5, JavaScript
- **Export Libraries**: openpyxl (Excel), ReportLab (PDF)
- **Authentication**: Custom PIN-based system

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Quick Start

1. **Clone/Download the project**
   ```bash
   # Navigate to your projects directory
   cd ~/Projects/store-transaction-manager
   ```

2. **Set up Virtual Environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\\Scripts\\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup**
   ```bash
   # Run migrations to create database tables
   python manage.py migrate
   ```

5. **Create Initial Users**
   ```bash
   # Create a superuser (admin) with PIN 1234
   python manage.py create_pin_user --pin 1234 --superuser
   
   # Create a regular user with PIN 5678
   python manage.py create_pin_user --pin 5678
   ```

6. **Start Development Server**
   ```bash
   python manage.py runserver
   ```

7. **Access the Application**
   - Web Interface: http://127.0.0.1:8000/
   - Admin Interface: http://127.0.0.1:8000/admin/
   - API Documentation: http://127.0.0.1:8000/api/

## Usage

### Web Interface

1. **Login**: Navigate to the root URL and enter your PIN
2. **View Transactions**: See all your transactions in a tabulated format
3. **Add Transaction**: Use the "Add Transaction" button to create new records
4. **Export Data**: Use the export dropdown to download Excel or PDF reports
5. **Logout**: Use the logout button in the navigation bar

### API Endpoints

#### Authentication
```bash
# Login with PIN
POST /api/auth/login/
{
    "pin": "1234"
}
```

#### Transactions
```bash
# List all transactions
GET /api/transactions/

# Create new transaction
POST /api/transactions/
{
    "transaction_type": "APES",
    "remark": "ATM withdrawal for emergency",
    "amount": "15000.00",
    "timestamp": "2024-01-01T10:00:00"
}

# Get specific transaction
GET /api/transactions/{id}/

# Update transaction
PUT /api/transactions/{id}/

# Delete transaction
DELETE /api/transactions/{id}/

# Export to Excel
GET /api/transactions/export_excel/

# Export to PDF
GET /api/transactions/export_pdf/
```

## Configuration

### Transaction Types
The system supports three transaction types:
- **APES/ATM**: For stock investments, ATM transactions, and trading activities
- **FOREX**: For foreign exchange trading
- **TRANSFER**: For fund transfers, deposits, and withdrawals

### Database Configuration
Currently configured with SQLite for easy setup. To use MySQL or PostgreSQL:

1. Install the appropriate database adapter
2. Update the `DATABASES` setting in `store_manager/settings.py`
3. Run migrations: `python manage.py migrate`

### Environment Variables
For production, consider using environment variables for:
- `SECRET_KEY`: Django secret key
- `DEBUG`: Set to False in production
- `ALLOWED_HOSTS`: Your domain names
- Database credentials

## Project Structure

```
store-transaction-manager/
├── store_manager/          # Main project configuration
│   ├── settings.py        # Django settings
│   ├── urls.py           # Main URL configuration
│   └── wsgi.py           # WSGI configuration
├── authentication/        # PIN-based authentication app
│   ├── models.py         # PINUser model
│   ├── backends.py       # Authentication backends
│   └── management/       # Management commands
├── transactions/          # Transaction management app
│   ├── models.py         # Transaction model
│   ├── views.py          # Views and API endpoints
│   ├── serializers.py    # DRF serializers
│   ├── utils.py          # Export utilities
│   └── urls.py           # URL patterns
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── authentication/   # Login templates
│   └── transactions/     # Transaction templates
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Security Features

- **PIN Protection**: All access requires valid PIN authentication
- **Session Security**: Secure session management with timeout
- **CSRF Protection**: Built-in Django CSRF protection
- **Input Validation**: Comprehensive form and API validation
- **SQL Injection Protection**: Django ORM prevents SQL injection
- **XSS Protection**: Template escaping and CSP headers

## Development

### Adding New Transaction Types
1. Update `TRANSACTION_TYPES` in `transactions/models.py`
2. Create and run migration: `python manage.py makemigrations && python manage.py migrate`
3. Update templates to include new type options

### Customizing Export Formats
- Excel exports: Modify `export_to_excel()` in `transactions/utils.py`
- PDF exports: Modify `export_to_pdf()` in `transactions/utils.py`

### API Extensions
Add new API endpoints by:
1. Creating new views in `transactions/views.py`
2. Adding URL patterns in `transactions/urls.py`
3. Creating appropriate serializers if needed

## Troubleshooting

### Common Issues

1. **Module Import Errors**: Ensure virtual environment is activated
2. **Database Issues**: Run `python manage.py migrate` after any model changes
3. **Static Files**: Run `python manage.py collectstatic` for production
4. **Permission Errors**: Ensure proper file permissions on database file

### Debug Mode
Enable debug mode by setting `DEBUG = True` in settings.py (development only).

## Production Deployment

For production deployment:

1. Set `DEBUG = False` in settings
2. Configure `ALLOWED_HOSTS` with your domain
3. Use a production database (PostgreSQL/MySQL)
4. Set up proper web server (nginx + gunicorn)
5. Configure static file serving
6. Set up SSL/HTTPS
7. Use environment variables for sensitive settings

## License

This project is developed for store transaction management. Ensure compliance with your organization's security and data protection policies.

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review Django and DRF documentation
3. Check server logs for detailed error messages

---

**Created with Django & Bootstrap** 🚀
