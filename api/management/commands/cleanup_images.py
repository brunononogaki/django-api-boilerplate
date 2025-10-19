from django.core.management.base import BaseCommand
from api.signals import cleanup_orphaned_images


class Command(BaseCommand):
    help = 'Clean up orphaned image files that are no longer referenced by any BlogPost'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )
    
    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(
                self.style.WARNING('🔍 DRY RUN - No files will be deleted')
            )
            
        self.stdout.write('🧹 Starting cleanup of orphaned image files...')
        
        if dry_run:
            # For dry run, we need to modify the cleanup function
            self.show_orphaned_files()
        else:
            deleted_count = cleanup_orphaned_images()
            
            if deleted_count > 0:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Successfully deleted {deleted_count} orphaned files')
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS('✅ No orphaned files found')
                )
    
    def show_orphaned_files(self):
        """Show what would be deleted in dry run mode."""
        from django.conf import settings
        from api.models import BlogPost
        import os
        import glob
        
        # Get all image files in media/blog_images
        media_root = settings.MEDIA_ROOT
        image_pattern = os.path.join(media_root, 'blog_images', '**', '*.*')
        image_files = glob.glob(image_pattern, recursive=True)
        
        # Get all image paths from database
        db_images = set()
        for post in BlogPost.objects.exclude(image='').exclude(image__isnull=True):
            if post.image:
                db_images.add(os.path.join(media_root, post.image.name))
        
        # Find orphaned files
        orphaned_files = []
        for file_path in image_files:
            if file_path not in db_images:
                orphaned_files.append(file_path)
        
        if orphaned_files:
            self.stdout.write(
                self.style.WARNING(f'📁 Found {len(orphaned_files)} orphaned files:')
            )
            for file_path in orphaned_files:
                self.stdout.write(f'  - {file_path}')
        else:
            self.stdout.write(
                self.style.SUCCESS('✅ No orphaned files found')
            )