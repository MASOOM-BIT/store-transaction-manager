from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone


class PINUserManager(BaseUserManager):
    def create_user(self, pin, **extra_fields):
        if not pin:
            raise ValueError('PIN is required')
        user = self.model(pin=pin, **extra_fields)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, pin, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(pin, **extra_fields)


class PINUser(AbstractBaseUser):
    pin = models.CharField(max_length=6, unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    last_login_at = models.DateTimeField(blank=True, null=True)
    
    objects = PINUserManager()
    
    USERNAME_FIELD = 'pin'
    REQUIRED_FIELDS = []
    
    def __str__(self):
        return f"PIN User: {self.pin}"
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        return self.is_superuser
