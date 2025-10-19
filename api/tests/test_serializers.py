from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import serializers
from api.models import Category, BlogPost
from api.serializers import CategorySerializer, BlogPostSerializer

User = get_user_model()


class CategorySerializerTest(TestCase):
    """Test cases for CategorySerializer"""
    
    def setUp(self):
        """Set up test data"""
        self.category_data = {
            'name': 'Technology'
        }
        self.category = Category.objects.create(**self.category_data)
    
    def test_category_serialization(self):
        """Test serializing a category instance"""
        serializer = CategorySerializer(instance=self.category)
        expected_data = {
            'id': self.category.id,
            'name': self.category.name,
            'slug': self.category.slug
        }
        self.assertEqual(serializer.data, expected_data)
    
    def test_category_deserialization(self):
        """Test deserializing category data"""
        data = {'name': 'Web Development'}
        serializer = CategorySerializer(data=data)
        self.assertTrue(serializer.is_valid())
        category = serializer.save()
        self.assertEqual(category.name, data['name'])
        self.assertTrue(category.slug)
    
    def test_category_serializer_fields(self):
        """Test that serializer includes expected fields"""
        serializer = CategorySerializer()
        expected_fields = {'id', 'name', 'slug'}
        self.assertEqual(set(serializer.fields.keys()), expected_fields)


class BlogPostSerializerTest(TestCase):
    """Test cases for BlogPostSerializer"""
    
    def setUp(self):
        """Set up test data"""
        self.user = User.objects.create_user(
            username='testauthor',
            email='author@example.com',
            password='testpassword123'
        )
        self.category = Category.objects.create(name='Technology')
        self.blog_post = BlogPost.objects.create(
            title='Test Blog Post',
            content='This is test content for the blog post.',
            author=self.user,
            category=self.category
        )
    
    def test_blog_post_serialization(self):
        """Test serializing a blog post instance"""
        serializer = BlogPostSerializer(instance=self.blog_post)
        data = serializer.data
        
        # Check basic fields
        self.assertEqual(data['id'], str(self.blog_post.id))
        self.assertEqual(data['title'], self.blog_post.title)
        self.assertEqual(data['content'], self.blog_post.content)
        
        # Check custom author field
        expected_author = {
            'id': str(self.user.id),
            'username': self.user.username
        }
        self.assertEqual(data['author'], expected_author)
        
        # Check custom category field
        expected_category = {
            'id': self.category.id,
            'name': self.category.name
        }
        self.assertEqual(data['category'], expected_category)
        
        # Check timestamp fields are present
        self.assertIn('created_at', data)
        self.assertIn('updated_at', data)
    
    def test_blog_post_serialization_without_author(self):
        """Test serializing a blog post without author"""
        blog_post = BlogPost.objects.create(
            title='No Author Post',
            content='Content without author',
            category=self.category
        )
        serializer = BlogPostSerializer(instance=blog_post)
        data = serializer.data
        self.assertIsNone(data['author'])
    
    def test_blog_post_serialization_without_category(self):
        """Test serializing a blog post without category"""
        blog_post = BlogPost.objects.create(
            title='No Category Post',
            content='Content without category',
            author=self.user
        )
        serializer = BlogPostSerializer(instance=blog_post)
        data = serializer.data
        self.assertIsNone(data['category'])
    
    def test_blog_post_deserialization_valid_data(self):
        """Test deserializing valid blog post data"""
        data = {
            'title': 'New Blog Post',
            'content': 'This is new content for the blog post.',
        }
        serializer = BlogPostSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        blog_post = serializer.save()
        self.assertEqual(blog_post.title, data['title'])
        self.assertEqual(blog_post.content, data['content'])
    
    def test_title_validation_too_short(self):
        """Test title validation - title too short"""
        data = {
            'title': 'Hi',  # Less than 5 characters
            'content': 'This content is fine.',
        }
        serializer = BlogPostSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)
        self.assertIn('Title must be at least 5 characters', str(serializer.errors['title']))
    
    def test_title_validation_valid_length(self):
        """Test title validation - valid length"""
        data = {
            'title': 'Valid Title',  # Exactly 5 characters or more
            'content': 'This content is fine.',
        }
        serializer = BlogPostSerializer(data=data)
        self.assertTrue(serializer.is_valid())
    
    def test_blog_post_serializer_fields(self):
        """Test that serializer includes expected fields"""
        serializer = BlogPostSerializer()
        expected_fields = {
            'id', 'title', 'content', 'image', 'image_url', 'author', 
            'created_at', 'updated_at', 'category'
        }
        self.assertEqual(set(serializer.fields.keys()), expected_fields)
    
    def test_get_author_method(self):
        """Test the get_author method"""
        serializer = BlogPostSerializer(instance=self.blog_post)
        author_data = serializer.get_author(self.blog_post)
        expected_author = {
            'id': str(self.user.id),
            'username': self.user.username
        }
        self.assertEqual(author_data, expected_author)
    
    def test_get_author_method_with_none(self):
        """Test get_author method when author is None"""
        blog_post = BlogPost.objects.create(
            title='No Author Post',
            content='Content without author'
        )
        serializer = BlogPostSerializer(instance=blog_post)
        author_data = serializer.get_author(blog_post)
        self.assertIsNone(author_data)
    
    def test_get_category_method(self):
        """Test the get_category method"""
        serializer = BlogPostSerializer(instance=self.blog_post)
        category_data = serializer.get_category(self.blog_post)
        expected_category = {
            'id': self.category.id,
            'name': self.category.name
        }
        self.assertEqual(category_data, expected_category)
    
    def test_get_category_method_with_none(self):
        """Test get_category method when category is None"""
        blog_post = BlogPost.objects.create(
            title='No Category Post',
            content='Content without category',
            author=self.user
        )
        serializer = BlogPostSerializer(instance=blog_post)
        category_data = serializer.get_category(blog_post)
        self.assertIsNone(category_data)
    
    def test_serializer_update(self):
        """Test updating a blog post through serializer"""
        data = {
            'title': 'Updated Title',
            'content': 'Updated content for the blog post.',
        }
        serializer = BlogPostSerializer(instance=self.blog_post, data=data)
        self.assertTrue(serializer.is_valid())
        updated_post = serializer.save()
        self.assertEqual(updated_post.title, data['title'])
        self.assertEqual(updated_post.content, data['content'])
        # Author and category should remain the same
        self.assertEqual(updated_post.author, self.user)
        self.assertEqual(updated_post.category, self.category)
    
    def test_image_url_method(self):
        """Test get_image_url method"""
        # Test with no image
        serializer = BlogPostSerializer(instance=self.blog_post)
        image_url = serializer.get_image_url(self.blog_post)
        self.assertIsNone(image_url)
        
        # Test with image would require actual file upload, 
        # which is tested in integration tests