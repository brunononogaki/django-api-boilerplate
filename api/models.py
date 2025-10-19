import uuid
from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify
import string
from random import SystemRandom


def blog_image_upload_path(instance, filename):
    """
    Generate upload path for blog post images.
    Path: media/blog_images/YYYY/MM/DD/uuid_filename.ext
    """
    import os
    from datetime import datetime
    
    # Get file extension
    ext = filename.split('.')[-1]
    # Generate new filename with UUID to avoid conflicts
    new_filename = f"{uuid.uuid4()}.{ext}"
    
    # Create path with date structure
    date_path = datetime.now().strftime('%Y/%m/%d')
    return f'blog_images/{date_path}/{new_filename}'


# User customized with UUID instead integer ID
class MyUser(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)


class Category(models.Model):
    name = models.CharField(max_length=65)
    slug = models.SlugField(unique=True, blank=True)  # blank=True permite campo vazio

    def save(self, *args, **kwargs):
        if not self.slug:
            rand_letters = ''.join(
                SystemRandom().choices(
                    string.ascii_letters + string.digits,
                    k=5,
                )
            )
            self.slug = slugify(f'{self.name}-{rand_letters}')
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    
    
class BlogPost(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=100)
    content = models.TextField()
    image = models.ImageField(
        upload_to=blog_image_upload_path,
        null=True,
        blank=True,
        help_text="Upload an image for this blog post (optional)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return self.title
        
    @property
    def image_url(self):
        """Return the full URL for the image if it exists."""
        if self.image:
            return self.image.url
        return None
    
