import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = 'Create superuser from environment variables'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force creation even if user exists (will update password)',
        )

    def handle(self, *args, **options):
        User = get_user_model()
        
        username = os.getenv('SUPERUSER_USERNAME', 'admin')
        email = os.getenv('SUPERUSER_EMAIL', 'admin@localhost')
        password = os.getenv('SUPERUSER_PASSWORD', 'admin123')
        
        try:
            existing_user = User.objects.get(username=username)
            
            if options['force']:
                existing_user.set_password(password)
                existing_user.email = email
                existing_user.is_superuser = True
                existing_user.is_staff = True
                existing_user.save()
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Superuser "{username}" updated successfully')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'⚠️  Superuser "{username}" already exists. Use --force to update.')
                )
                # Exit with success code (0) even if user exists
                return
                
        except User.DoesNotExist:
            try:
                User.objects.create_superuser(username, email, password)
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Superuser "{username}" created successfully')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'❌ Error creating superuser: {e}')
                )
                # Only exit with error code if creation actually fails
                return