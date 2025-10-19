from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from django.core.files.storage import default_storage
from .models import BlogPost
import os


@receiver(post_delete, sender=BlogPost)
def delete_blogpost_image_on_delete(sender, instance, **kwargs):
    """
    Deletes image file from filesystem when BlogPost object is deleted.
    """
    if instance.image:
        if default_storage.exists(instance.image.name):
            default_storage.delete(instance.image.name)
            print(f"🗑️ Deleted image: {instance.image.name}")


@receiver(pre_save, sender=BlogPost)
def delete_old_image_on_update(sender, instance, **kwargs):
    """
    Deletes old image file when BlogPost image is updated.
    """
    if not instance.pk:
        return  # New instance, nothing to delete
        
    try:
        old_instance = BlogPost.objects.get(pk=instance.pk)
    except BlogPost.DoesNotExist:
        return  # Instance doesn't exist yet
        
    # Check if image field has changed
    if old_instance.image and old_instance.image != instance.image:
        if default_storage.exists(old_instance.image.name):
            default_storage.delete(old_instance.image.name)
            print(f"🗑️ Deleted old image: {old_instance.image.name}")


def cleanup_orphaned_images():
    """
    Utility function to clean up orphaned images.
    Can be run manually or as a management command.
    """
    from django.conf import settings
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
    
    # Delete orphaned files
    deleted_count = 0
    for file_path in orphaned_files:
        try:
            os.remove(file_path)
            deleted_count += 1
            print(f"🗑️ Deleted orphaned file: {file_path}")
        except OSError as e:
            print(f"❌ Error deleting {file_path}: {e}")
    
    # Clean up empty directories
    _cleanup_empty_directories(os.path.join(media_root, 'blog_images'))
    
    return deleted_count


def _cleanup_empty_directories(path):
    """
    Recursively delete empty directories.
    """
    try:
        for root, dirs, files in os.walk(path, topdown=False):
            for directory in dirs:
                dir_path = os.path.join(root, directory)
                try:
                    os.rmdir(dir_path)  # Only removes if empty
                    print(f"🗑️ Removed empty directory: {dir_path}")
                except OSError:
                    pass  # Directory not empty, ignore
    except OSError:
        pass