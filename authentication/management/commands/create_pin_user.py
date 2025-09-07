"""
Django management command to create PIN-based users.
This command allows administrators to create new users with PIN authentication
from the command line, making initial setup easier.

Usage:
    python manage.py create_pin_user --pin 1234
    python manage.py create_pin_user --pin 1234 --superuser
"""

from django.core.management.base import BaseCommand, CommandError
from django.core.exceptions import ValidationError
from authentication.models import PINUser


class Command(BaseCommand):
    """
    Management command to create PIN-based users.
    
    This command provides a convenient way to create users with PIN authentication
    from the command line, which is especially useful for initial system setup
    and creating the first admin user.
    """
    
    help = 'Create a new PIN-based user for the store transaction system'
    
    def add_arguments(self, parser):
        """
        Define command line arguments.
        
        Args:
            parser: ArgumentParser instance to add arguments to
        """
        # Required PIN argument
        parser.add_argument(
            '--pin',
            type=str,
            required=True,
            help='4-6 digit PIN for the user (required)'
        )
        
        # Optional superuser flag
        parser.add_argument(
            '--superuser',
            action='store_true',
            help='Create user with superuser privileges (optional)'
        )
    
    def handle(self, *args, **options):
        """
        Execute the command to create a PIN user.
        
        Args:
            *args: Positional arguments (not used)
            **options: Dictionary containing parsed command line options
            
        Raises:
            CommandError: If PIN validation fails or user creation fails
        """
        pin = options['pin']
        is_superuser = options['superuser']
        
        # Validate PIN format
        if not self.validate_pin(pin):
            raise CommandError(
                'Invalid PIN format. PIN must be 4-6 digits and contain only numbers.'
            )
        
        try:
            # Check if user with this PIN already exists
            if PINUser.objects.filter(pin=pin).exists():
                raise CommandError(f'User with PIN {pin} already exists.')
            
            # Create the user
            if is_superuser:
                user = PINUser.objects.create_superuser(pin=pin)
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully created superuser with PIN: {pin}')
                )
                self.stdout.write(
                    self.style.WARNING('This user has admin privileges and can access Django admin.')
                )
            else:
                user = PINUser.objects.create_user(pin=pin)
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully created user with PIN: {pin}')
                )
            
            # Display user information
            self.stdout.write(f'User ID: {user.id}')
            self.stdout.write(f'Is Active: {user.is_active}')
            self.stdout.write(f'Is Staff: {user.is_staff}')
            self.stdout.write(f'Is Superuser: {user.is_superuser}')
            self.stdout.write(f'Created: {user.created_at}')
            
            # Security reminder
            self.stdout.write('')
            self.stdout.write(
                self.style.WARNING('SECURITY REMINDER:')
            )
            self.stdout.write(
                'Please ensure the PIN is kept secure and shared only with authorized users.'
            )
            
        except ValidationError as e:
            raise CommandError(f'Validation error: {e}')
        except Exception as e:
            raise CommandError(f'Error creating user: {e}')
    
    def validate_pin(self, pin):
        """
        Validate PIN format and requirements.
        
        Args:
            pin (str): PIN to validate
            
        Returns:
            bool: True if PIN is valid, False otherwise
        """
        # Check if PIN is a string of digits
        if not isinstance(pin, str) or not pin.isdigit():
            return False
        
        # Check PIN length (4-6 digits)
        if len(pin) < 4 or len(pin) > 6:
            return False
        
        return True
