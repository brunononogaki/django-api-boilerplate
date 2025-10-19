import uuid
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from api.models import Category, BlogPost

User = get_user_model()


class MyUserModelTest(TestCase):
    """Test cases for the custom MyUser model"""
    
    def test_create_user_with_uuid_id(self):
        """Test that user is created with UUID primary key"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        self.assertIsInstance(user.id, uuid.UUID)
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('testpassword123'))
    
    def test_create_superuser(self):
        """Test that superuser is created correctly"""
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpassword123'
        )
        self.assertTrue(admin_user.is_superuser)
        self.assertTrue(admin_user.is_staff)
    
    def test_user_string_representation(self):
        """Test the string representation of user"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        self.assertEqual(str(user), 'testuser')


class CategoryModelTest(TestCase):
    """Test cases for the Category model"""
    
    def setUp(self):
        """Set up test data"""
        self.category_name = "Technology"
    
    def test_create_category(self):
        """Test creating a category"""
        category = Category.objects.create(name=self.category_name)
        self.assertEqual(category.name, self.category_name)
        self.assertTrue(category.slug)
        self.assertIn('technology', category.slug.lower())
    
    def test_category_slug_auto_generation(self):
        """Test that slug is automatically generated"""
        category = Category.objects.create(name="Web Development")
        self.assertTrue(category.slug)
        self.assertIn('web-development', category.slug.lower())
        # Check that random letters are added
        self.assertTrue(len(category.slug) > len('web-development'))
    
    def test_category_slug_uniqueness(self):
        """Test that slugs are unique even for same names"""
        category1 = Category.objects.create(name="Python")
        category2 = Category.objects.create(name="Python")
        self.assertNotEqual(category1.slug, category2.slug)
    
    def test_category_string_representation(self):
        """Test the string representation of category"""
        category = Category.objects.create(name=self.category_name)
        self.assertEqual(str(category), self.category_name)
    
    def test_category_slug_unique_constraint(self):
        """Test that slug unique constraint works"""
        Category.objects.create(name="Test", slug="test-slug")
        with self.assertRaises(IntegrityError):
            Category.objects.create(name="Test2", slug="test-slug")


class BlogPostModelTest(TestCase):
    """Test cases for the BlogPost model"""
    
    def setUp(self):
        """Set up test data"""
        self.user = User.objects.create_user(
            username='author',
            email='author@example.com',
            password='authorpassword123'
        )
        self.category = Category.objects.create(name="Technology")
        self.blog_post_data = {
            'title': 'Test Blog Post',
            'content': 'This is a test blog post content.',
            'author': self.user,
            'category': self.category
        }
    
    def test_create_blog_post(self):
        """Test creating a blog post"""
        blog_post = BlogPost.objects.create(**self.blog_post_data)
        self.assertEqual(blog_post.title, self.blog_post_data['title'])
        self.assertEqual(blog_post.content, self.blog_post_data['content'])
        self.assertEqual(blog_post.author, self.user)
        self.assertEqual(blog_post.category, self.category)
        self.assertIsInstance(blog_post.id, uuid.UUID)
    
    def test_blog_post_without_category(self):
        """Test creating a blog post without category"""
        blog_post_data = self.blog_post_data.copy()
        del blog_post_data['category']
        blog_post = BlogPost.objects.create(**blog_post_data)
        self.assertIsNone(blog_post.category)
    
    def test_blog_post_without_author(self):
        """Test creating a blog post without author"""
        blog_post_data = self.blog_post_data.copy()
        del blog_post_data['author']
        blog_post = BlogPost.objects.create(**blog_post_data)
        self.assertIsNone(blog_post.author)
    
    def test_blog_post_timestamps(self):
        """Test that created_at and updated_at are set correctly"""
        blog_post = BlogPost.objects.create(**self.blog_post_data)
        self.assertIsNotNone(blog_post.created_at)
        self.assertIsNotNone(blog_post.updated_at)
        
        # Update the post and check updated_at changes
        original_updated_at = blog_post.updated_at
        blog_post.title = "Updated Title"
        blog_post.save()
        self.assertGreater(blog_post.updated_at, original_updated_at)
    
    def test_blog_post_string_representation(self):
        """Test the string representation of blog post"""
        blog_post = BlogPost.objects.create(**self.blog_post_data)
        self.assertEqual(str(blog_post), self.blog_post_data['title'])
    
    def test_blog_post_foreign_key_cascade(self):
        """Test foreign key behavior when related objects are deleted"""
        blog_post = BlogPost.objects.create(**self.blog_post_data)
        
        # Delete user, blog post author should be set to null
        user_id = self.user.id
        self.user.delete()
        blog_post.refresh_from_db()
        self.assertIsNone(blog_post.author)
        
        # Delete category, blog post category should be set to null
        category_id = self.category.id
        self.category.delete()
        blog_post.refresh_from_db()
        self.assertIsNone(blog_post.category)