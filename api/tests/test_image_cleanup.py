from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.conf import settings
from api.models import BlogPost
from api.signals import cleanup_orphaned_images
import os
import tempfile
from PIL import Image

User = get_user_model()


class ImageCleanupTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def create_test_image(self, name='test.jpg'):
        """Create a test image file."""
        try:
            # Create a simple test image
            image = Image.new('RGB', (100, 100), color='red')
            temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
            image.save(temp_file.name, 'JPEG')
            
            # Create Django uploaded file
            with open(temp_file.name, 'rb') as f:
                content = f.read()
            
            uploaded_file = SimpleUploadedFile(
                name=name,
                content=content,
                content_type='image/jpeg'
            )
            
            # Clean up temp file
            os.unlink(temp_file.name)
            return uploaded_file
            
        except Exception:
            # Fallback: create a simple fake image file
            fake_image_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82'
            return SimpleUploadedFile(
                name=name,
                content=fake_image_content,
                content_type='image/png'
            )
    
    def test_image_deleted_with_post(self):
        """Test that image is deleted when post is deleted."""
        # Create post with image
        image_file = self.create_test_image('test_delete.jpg')
        post = BlogPost.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user,
            image=image_file
        )
        
        # Verify image file exists
        image_path = post.image.path
        self.assertTrue(os.path.exists(image_path))
        
        # Delete post
        post.delete()
        
        # Verify image file is deleted
        self.assertFalse(os.path.exists(image_path))
    
    def test_old_image_deleted_on_update(self):
        """Test that old image is deleted when post image is updated."""
        # Create post with first image
        image_file1 = self.create_test_image('test_update1.jpg')
        post = BlogPost.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user,
            image=image_file1
        )
        
        # Store path of first image
        first_image_path = post.image.path
        self.assertTrue(os.path.exists(first_image_path))
        
        # Update with second image
        image_file2 = self.create_test_image('test_update2.jpg')
        post.image = image_file2
        post.save()
        
        # Verify first image is deleted, second exists
        self.assertFalse(os.path.exists(first_image_path))
        self.assertTrue(os.path.exists(post.image.path))
        
        # Clean up
        post.delete()
    
    def test_cleanup_orphaned_images(self):
        """Test manual cleanup of orphaned images."""
        from django.conf import settings
        import tempfile
        
        # Create a temporary image file directly in the media directory
        media_root = settings.MEDIA_ROOT
        blog_images_dir = os.path.join(media_root, 'blog_images', '2025', '10', '19')
        os.makedirs(blog_images_dir, exist_ok=True)
        
        # Create orphaned image file
        orphan_image_path = os.path.join(blog_images_dir, 'orphan_test.jpg')
        with open(orphan_image_path, 'wb') as f:
            f.write(b'fake orphaned image content')
        
        # Verify file exists
        self.assertTrue(os.path.exists(orphan_image_path))
        
        # Run cleanup (should find and delete the orphan)
        deleted_count = cleanup_orphaned_images()
        
        # Image should be deleted now
        self.assertFalse(os.path.exists(orphan_image_path))
        self.assertGreaterEqual(deleted_count, 1)  # At least 1 file should be deleted
    
    def tearDown(self):
        """Clean up any remaining test files."""
        # Clean up any remaining files
        cleanup_orphaned_images()