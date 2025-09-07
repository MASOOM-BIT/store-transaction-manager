from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from django.db.models import Sum
from datetime import datetime
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from authentication.models import PINUser
from authentication.backends import SessionPINAuthentication
from .models import Transaction
from .serializers import TransactionSerializer, TransactionListSerializer, LoginSerializer
from .utils import export_to_excel, export_to_pdf


class TransactionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Transaction CRUD operations
    """
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'list':
            return TransactionListSerializer
        return TransactionSerializer
    
    @action(detail=False, methods=['get'])
    def export_excel(self, request):
        """
        Export transactions to Excel format
        """
        queryset = self.get_queryset()
        response = export_to_excel(queryset)
        return response
    
    @action(detail=False, methods=['get'])
    def export_pdf(self, request):
        """
        Export transactions to PDF format
        """
        queryset = self.get_queryset()
        response = export_to_pdf(queryset)
        return response


class LoginView(APIView):
    """
    API view for PIN-based authentication
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            pin = serializer.validated_data['pin']
            try:
                user = PINUser.objects.get(pin=pin, is_active=True)
                user.last_login_at = timezone.now()
                user.save(update_fields=['last_login_at'])
                return Response({'message': 'Login successful', 'pin': pin}, status=status.HTTP_200_OK)
            except PINUser.DoesNotExist:
                return Response({'error': 'Invalid PIN'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Web Interface Views
def login_view(request):
    """Web interface login view"""
    if request.method == 'POST':
        pin = request.POST.get('pin')
        try:
            user = PINUser.objects.get(pin=pin, is_active=True)
            request.session['pin'] = pin
            user.last_login_at = timezone.now()
            user.save(update_fields=['last_login_at'])
            return redirect('transaction_list')
        except PINUser.DoesNotExist:
            messages.error(request, 'Invalid PIN')
    return render(request, 'authentication/login.html')


def logout_view(request):
    """Web interface logout view"""
    request.session.pop('pin', None)
    return redirect('login')


def transaction_list(request):
    """Web interface transaction list view"""
    if not request.session.get('pin'):
        return redirect('login')
    
    try:
        user = PINUser.objects.get(pin=request.session.get('pin'))
        transactions = Transaction.objects.filter(user=user).order_by('-timestamp')
        
        # Calculate total amount
        total_amount = transactions.aggregate(Sum('amount'))['amount__sum'] or 0
        
        context = {
            'transactions': transactions,
            'total_amount': total_amount
        }
        return render(request, 'transactions/list.html', context)
    except PINUser.DoesNotExist:
        request.session.pop('pin', None)
        return redirect('login')


def transaction_create(request):
    """Web interface transaction create view"""
    if not request.session.get('pin'):
        return redirect('login')
    
    if request.method == 'POST':
        try:
            user = PINUser.objects.get(pin=request.session.get('pin'))
            # Handle timestamp properly to avoid timezone warnings
            from django.utils.dateparse import parse_datetime
            timestamp_str = request.POST.get('timestamp')
            if timestamp_str:
                timestamp = parse_datetime(timestamp_str)
                if not timestamp:
                    timestamp = timezone.now()
            else:
                timestamp = timezone.now()
            
            transaction = Transaction(
                user=user,
                transaction_type=request.POST.get('transaction_type'),
                remark=request.POST.get('remark'),
                amount=request.POST.get('amount'),
                timestamp=timestamp
            )
            transaction.save()
            messages.success(request, 'Transaction created successfully')
            
            # Check if user wants to add another transaction
            if request.POST.get('action') == 'save_and_new':
                return redirect('transaction_create')
            else:
                return redirect('transaction_list')
        except Exception as e:
            messages.error(request, f'Error creating transaction: {str(e)}')
    
    return render(request, 'transactions/create.html')


def transaction_edit(request, transaction_id):
    """Web interface transaction edit view"""
    if not request.session.get('pin'):
        return redirect('login')
    
    try:
        user = PINUser.objects.get(pin=request.session.get('pin'))
        transaction = Transaction.objects.get(id=transaction_id, user=user)
    except (PINUser.DoesNotExist, Transaction.DoesNotExist):
        messages.error(request, 'Transaction not found or access denied')
        return redirect('transaction_list')
    
    if request.method == 'POST':
        try:
            # Handle timestamp properly
            from django.utils.dateparse import parse_datetime
            timestamp_str = request.POST.get('timestamp')
            if timestamp_str:
                timestamp = parse_datetime(timestamp_str)
                if not timestamp:
                    timestamp = transaction.timestamp  # Keep original if parsing fails
            else:
                timestamp = transaction.timestamp
            
            # Update transaction fields
            transaction.transaction_type = request.POST.get('transaction_type')
            transaction.remark = request.POST.get('remark')
            transaction.amount = request.POST.get('amount')
            transaction.timestamp = timestamp
            transaction.save()
            
            messages.success(request, 'Transaction updated successfully')
            return redirect('transaction_list')
        except Exception as e:
            messages.error(request, f'Error updating transaction: {str(e)}')
    
    return render(request, 'transactions/edit.html', {'transaction': transaction})


def transaction_delete(request, transaction_id):
    """Web interface transaction delete view"""
    if not request.session.get('pin'):
        return redirect('login')
    
    try:
        user = PINUser.objects.get(pin=request.session.get('pin'))
        transaction = Transaction.objects.get(id=transaction_id, user=user)
    except (PINUser.DoesNotExist, Transaction.DoesNotExist):
        messages.error(request, 'Transaction not found or access denied')
        return redirect('transaction_list')
    
    if request.method == 'POST':
        try:
            transaction.delete()
            messages.success(request, 'Transaction deleted successfully')
        except Exception as e:
            messages.error(request, f'Error deleting transaction: {str(e)}')
    
    return redirect('transaction_list')


def export_excel_web(request):
    """Web interface Excel export view with session authentication"""
    if not request.session.get('pin'):
        messages.error(request, 'Please log in to export data')
        return redirect('login')
    
    try:
        user = PINUser.objects.get(pin=request.session.get('pin'))
        transactions = Transaction.objects.filter(user=user)
        from .utils import export_to_excel
        response = export_to_excel(transactions)
        return response
    except Exception as e:
        messages.error(request, f'Error exporting data: {str(e)}')
        return redirect('transaction_list')


def export_pdf_web(request):
    """Web interface PDF export view with session authentication"""
    if not request.session.get('pin'):
        messages.error(request, 'Please log in to export data')
        return redirect('login')
    
    try:
        user = PINUser.objects.get(pin=request.session.get('pin'))
        transactions = Transaction.objects.filter(user=user)
        from .utils import export_to_pdf
        response = export_to_pdf(transactions)
        return response
    except Exception as e:
        messages.error(request, f'Error exporting data: {str(e)}')
        return redirect('transaction_list')


def get_daily_totals(request):
    """Get daily totals by category for a specific date"""
    if not request.session.get('pin'):
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    try:
        user = PINUser.objects.get(pin=request.session.get('pin'))
        date_str = request.GET.get('date')
        
        if not date_str:
            return JsonResponse({'error': 'Date parameter required'}, status=400)
        
        # Parse the date
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return JsonResponse({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
        
        # Get transactions for the selected date
        transactions = Transaction.objects.filter(
            user=user,
            timestamp__date=selected_date
        )
        
        # Calculate totals by category
        totals = {}
        for choice_code, choice_display in Transaction.TRANSACTION_TYPES:
            total = transactions.filter(transaction_type=choice_code).aggregate(Sum('amount'))['amount__sum'] or 0
            count = transactions.filter(transaction_type=choice_code).count()
            totals[choice_code] = {
                'display_name': choice_display,
                'total': float(total),
                'count': count
            }
        
        # Calculate grand total
        grand_total = transactions.aggregate(Sum('amount'))['amount__sum'] or 0
        total_count = transactions.count()
        
        return JsonResponse({
            'date': date_str,
            'totals': totals,
            'grand_total': float(grand_total),
            'total_count': total_count
        })
        
    except PINUser.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=401)
    except Exception as e:
        return JsonResponse({'error': f'Error retrieving data: {str(e)}'}, status=500)
