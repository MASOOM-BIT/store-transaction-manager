"""
URL configuration for the transactions app.
This module defines all URL patterns for transaction-related views,
including both web interface and API endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create DRF router for API endpoints
# This automatically generates URL patterns for CRUD operations
router = DefaultRouter()
router.register(r'transactions', views.TransactionViewSet, basename='transaction')

# URL patterns for the transactions app
urlpatterns = [
    # Web Interface URLs
    # These routes handle the HTML-based user interface
    
    # Authentication routes
    path('', views.login_view, name='login'),  # Root URL redirects to login
    path('login/', views.login_view, name='login'),  # Explicit login URL
    path('logout/', views.logout_view, name='logout'),  # Logout functionality
    
    # Transaction management routes
    path('transactions/', views.transaction_list, name='transaction_list'),  # List all transactions
    path('transactions/create/', views.transaction_create, name='transaction_create'),  # Create new transaction
    path('transactions/edit/<int:transaction_id>/', views.transaction_edit, name='transaction_edit'),  # Edit transaction
    path('transactions/delete/<int:transaction_id>/', views.transaction_delete, name='transaction_delete'),  # Delete transaction
    
    # Web export routes (session-based authentication)
    path('transactions/export/excel/', views.export_excel_web, name='export_excel_web'),  # Excel export for web
    path('transactions/export/pdf/', views.export_pdf_web, name='export_pdf_web'),  # PDF export for web
    
    # Daily totals route
    path('transactions/daily-totals/', views.get_daily_totals, name='daily_totals'),  # Daily totals by category
    
    # API Routes
    # These routes handle REST API endpoints for programmatic access
    path('api/auth/login/', views.LoginView.as_view(), name='api_login'),  # API authentication
    path('api/', include(router.urls)),  # Include all DRF router URLs under /api/
    
    # Additional API endpoints that aren't part of the standard CRUD operations
    # Export functionality URLs
    path('api/transactions/export_excel/', 
         views.TransactionViewSet.as_view({'get': 'export_excel'}), 
         name='export_excel'),
    path('api/transactions/export_pdf/', 
         views.TransactionViewSet.as_view({'get': 'export_pdf'}), 
         name='export_pdf'),
]

# URL pattern structure explanation:
# - Root URLs ('', 'login/') handle user authentication
# - 'transactions/' URLs handle the main web interface
# - 'api/' URLs handle REST API endpoints
# - Export URLs provide data export functionality
