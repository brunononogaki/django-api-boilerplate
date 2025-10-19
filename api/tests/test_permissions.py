from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory
from rest_framework.request import Request
from rest_framework import permissions
from api.models import BlogPost, Category
from api.permissions import IsAuthorOrReadOnly, IsAuthorOnly

User = get_user_model()


class IsAuthorOrReadOnlyPermissionTest(TestCase):
    """Test cases for IsAuthorOrReadOnly permission"""
    
    def setUp(self):
        """Set up test data"""
        self.factory = APIRequestFactory()
        self.permission = IsAuthorOrReadOnly()
        
        # Create users
        self.author = User.objects.create_user(
            username='author',
            email='author@example.com',
            password='password123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='password123'
        )
        
        # Create a blog post
        self.category = Category.objects.create(name='Technology')
        self.blog_post = BlogPost.objects.create(
            title='Test Post',
            content='Test content',
            author=self.author,
            category=self.category
        )
    
    def test_safe_methods_allowed_for_any_user(self):
        """Test that safe methods (GET, HEAD, OPTIONS) are allowed for any user"""
        # Test GET request
        request = self.factory.get('/api/posts/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test HEAD request
        request = self.factory.head('/api/posts/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test OPTIONS request
        request = self.factory.options('/api/posts/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_safe_methods_allowed_for_anonymous_user(self):
        """Test that safe methods are allowed for anonymous users"""
        from django.contrib.auth.models import AnonymousUser
        
        request = self.factory.get('/api/posts/')
        drf_request = Request(request)
        drf_request.user = AnonymousUser()  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_author_can_edit_own_post(self):
        """Test that author can edit their own post"""
        # Test PUT request
        request = self.factory.put('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = self.author  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test PATCH request
        request = self.factory.patch('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = self.author  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_author_can_delete_own_post(self):
        """Test that author can delete their own post"""
        request = self.factory.delete('/api/posts/1/')
        drf_request = Request(request)
        drf_request.user = self.author  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_non_author_cannot_edit_post(self):
        """Test that non-author cannot edit a post"""
        # Test PUT request
        request = self.factory.put('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test PATCH request
        request = self.factory.patch('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_non_author_cannot_delete_post(self):
        """Test that non-author cannot delete a post"""
        request = self.factory.delete('/api/posts/1/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_anonymous_user_cannot_edit_post(self):
        """Test that anonymous user cannot edit a post"""
        from django.contrib.auth.models import AnonymousUser
        
        request = self.factory.put('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = AnonymousUser()  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_post_without_author(self):
        """Test permission behavior when post has no author"""
        post_without_author = BlogPost.objects.create(
            title='No Author Post',
            content='Content without author'
        )
        
        # Safe methods should still work
        request = self.factory.get('/api/posts/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, post_without_author
            )
        )
        
        # Non-safe methods should be denied for everyone
        request = self.factory.put('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, post_without_author
            )
        )


class IsAuthorOnlyPermissionTest(TestCase):
    """Test cases for IsAuthorOnly permission"""
    
    def setUp(self):
        """Set up test data"""
        self.factory = APIRequestFactory()
        self.permission = IsAuthorOnly()
        
        # Create users
        self.author = User.objects.create_user(
            username='author',
            email='author@example.com',
            password='password123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='password123'
        )
        
        # Create a blog post
        self.category = Category.objects.create(name='Technology')
        self.blog_post = BlogPost.objects.create(
            title='Test Post',
            content='Test content',
            author=self.author,
            category=self.category
        )
    
    def test_author_has_all_permissions(self):
        """Test that author has all permissions for their post"""
        # Test GET request
        request = self.factory.get('/api/posts/1/')
        drf_request = Request(request)
        drf_request.user = self.author  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test PUT request
        request = self.factory.put('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = self.author  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test DELETE request
        request = self.factory.delete('/api/posts/1/')
        drf_request = Request(request)
        drf_request.user = self.author  # Set user properly
        
        self.assertTrue(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_non_author_has_no_permissions(self):
        """Test that non-author has no permissions"""
        # Test GET request
        request = self.factory.get('/api/posts/1/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test PUT request
        request = self.factory.put('/api/posts/1/', {'title': 'Updated'})
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
        
        # Test DELETE request
        request = self.factory.delete('/api/posts/1/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_anonymous_user_has_no_permissions(self):
        """Test that anonymous user has no permissions"""
        from django.contrib.auth.models import AnonymousUser
        
        request = self.factory.get('/api/posts/1/')
        drf_request = Request(request)
        drf_request.user = AnonymousUser()  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, self.blog_post
            )
        )
    
    def test_post_without_author(self):
        """Test permission behavior when post has no author"""
        post_without_author = BlogPost.objects.create(
            title='No Author Post',
            content='Content without author'
        )
        
        # No one should have access to a post without an author
        request = self.factory.get('/api/posts/')
        drf_request = Request(request)
        drf_request.user = self.other_user  # Set user properly
        
        self.assertFalse(
            self.permission.has_object_permission(
                drf_request, None, post_without_author
            )
        )