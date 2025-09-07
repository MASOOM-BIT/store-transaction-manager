from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.utils import timezone
from .models import PINUser


class PINAuthentication(BaseAuthentication):
    """
    Custom authentication backend that authenticates users based on PIN.
    """
    
    def authenticate(self, request):
        pin = request.META.get('HTTP_PIN') or request.data.get('pin')
        
        if not pin:
            return None
            
        try:
            user = PINUser.objects.get(pin=pin, is_active=True)
            # Update last login time
            user.last_login_at = timezone.now()
            user.save(update_fields=['last_login_at'])
            return (user, None)
        except PINUser.DoesNotExist:
            raise AuthenticationFailed('Invalid PIN')
    
    def authenticate_header(self, request):
        return 'PIN'


class SessionPINAuthentication(BaseAuthentication):
    """
    Session-based authentication for web interface
    """
    
    def authenticate(self, request):
        pin = request.session.get('pin')
        
        if not pin:
            return None
            
        try:
            user = PINUser.objects.get(pin=pin, is_active=True)
            return (user, None)
        except PINUser.DoesNotExist:
            return None
