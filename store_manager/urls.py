"""
URL configuration for store_manager project.

This is the main URL configuration file for the Store Transaction Manager.
It routes requests to appropriate app-specific URL configurations.

Project Structure:
- /admin/ : Django admin interface for data management
- / : Main application (transactions app) - handles login, transactions, API endpoints

The transactions app handles:
- PIN-based authentication system
- Transaction CRUD operations (web interface)
- REST API endpoints for programmatic access
- Data export functionality (Excel/PDF)
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Main URL patterns for the project
urlpatterns = [
    # Django admin interface - accessible at /admin/
    # Provides database management interface for superusers
    path('admin/', admin.site.urls),
    
    # Include all URLs from transactions app at root level
    # This makes the main app accessible directly from domain root
    # All routes defined in transactions/urls.py will be available
    path('', include('transactions.urls')),
]

# Serve static files during development
# In production, this should be handled by web server (nginx/apache)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    # Note: MEDIA_URL handling would go here if we had file uploads
