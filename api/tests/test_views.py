import json
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from api.models import BlogPost, Category

User = get_user_model()


class BlogPostViewTest(APITestCase):
    """Test cases for BlogPost API views"""
    
    def setUp(self):
        """Set up test data"""
        self.client = APIClient()
        
        # Create users
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpassword123'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpassword123'
        )
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpassword123'
        )
        
        # Create categories
        self.category1 = Category.objects.create(name='Technology')
        self.category2 = Category.objects.create(name='Health')
        
        # Create blog posts
        self.post1 = BlogPost.objects.create(
            title='First Post',
            content='Content of the first post',
            author=self.user1,
            category=self.category1
        )
        self.post2 = BlogPost.objects.create(
            title='Second Post',
            content='Content of the second post',
            author=self.user2,
            category=self.category2
        )
        
        # URLs
        self.list_create_url = reverse('blogpost-view-create')
    
    def get_tokens_for_user(self, user):
        """Get JWT tokens for a user"""
        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    
    def authenticate_user(self, user):
        """Authenticate a user by setting the authorization header"""
        tokens = self.get_tokens_for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens["access"]}')
    
    def test_blogpost_list_requires_authentication(self):
        """Test that listing blog posts requires authentication"""
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_blogpost_list_authenticated(self):
        """Test listing blog posts when authenticated"""
        self.authenticate_user(self.user1)
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_blogpost_create_authenticated(self):
        """Test creating a blog post when authenticated"""
        self.authenticate_user(self.user1)
        data = {
            'title': 'New Post',
            'content': 'Content of the new post',
            'category': self.category1.id
        }
        response = self.client.post(self.list_create_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], data['title'])
        self.assertEqual(response.data['author']['id'], str(self.user1.id))
    
    def test_blogpost_create_unauthenticated(self):
        """Test that creating a blog post requires authentication"""
        data = {
            'title': 'New Post',
            'content': 'Content of the new post'
        }
        response = self.client.post(self.list_create_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_blogpost_create_invalid_title(self):
        """Test creating a blog post with invalid title (too short)"""
        self.authenticate_user(self.user1)
        data = {
            'title': 'Hi',  # Too short
            'content': 'Content of the new post'
        }
        response = self.client.post(self.list_create_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
    
    def test_blogpost_pagination(self):
        """Test blog post pagination"""
        self.authenticate_user(self.user1)
        
        # Create more posts to test pagination (page_size is 2)
        for i in range(3, 6):
            BlogPost.objects.create(
                title=f'Post {i}',
                content=f'Content of post {i}',
                author=self.user1
            )
        
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
        self.assertEqual(len(response.data['results']), 2)  # Page size is 2
        self.assertIn('next', response.data)
    
    def test_blogpost_search(self):
        """Test blog post search functionality"""
        self.authenticate_user(self.user1)
        
        # Search by title
        response = self.client.get(self.list_create_url, {'search': 'First'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'First Post')
        
        # Search by content
        response = self.client.get(self.list_create_url, {'search': 'first post'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_blogpost_filter_by_author(self):
        """Test filtering blog posts by author"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(self.list_create_url, {'author': self.user1.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['author']['id'], str(self.user1.id))
    
    def test_blogpost_filter_by_category(self):
        """Test filtering blog posts by category"""
        self.authenticate_user(self.user1)
        
        response = self.client.get(self.list_create_url, {'category': self.category1.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['category']['id'], self.category1.id)
    
    def test_blogpost_ordering(self):
        """Test ordering blog posts"""
        self.authenticate_user(self.user1)
        
        # Test ordering by title
        response = self.client.get(self.list_create_url, {'ordering': 'title'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [post['title'] for post in response.data['results']]
        self.assertEqual(titles, sorted(titles))
        
        # Test ordering by title descending
        response = self.client.get(self.list_create_url, {'ordering': '-title'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [post['title'] for post in response.data['results']]
        self.assertEqual(titles, sorted(titles, reverse=True))
    
    def test_blogpost_retrieve_detail(self):
        """Test retrieving a specific blog post"""
        self.authenticate_user(self.user1)
        url = reverse('blogpost-retrieve-update-destroy', kwargs={'pk': self.post1.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], str(self.post1.id))
    
    def test_blogpost_update_by_author(self):
        """Test updating a blog post by its author"""
        self.authenticate_user(self.user1)
        url = reverse('blogpost-retrieve-update-destroy', kwargs={'pk': self.post1.id})
        data = {
            'title': 'Updated First Post',
            'content': 'Updated content'
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], data['title'])
    
    def test_blogpost_update_by_non_author(self):
        """Test that non-author cannot update a blog post"""
        self.authenticate_user(self.user2)  # Different user
        url = reverse('blogpost-retrieve-update-destroy', kwargs={'pk': self.post1.id})
        data = {
            'title': 'Updated First Post',
            'content': 'Updated content'
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_blogpost_delete_by_author(self):
        """Test deleting a blog post by its author"""
        self.authenticate_user(self.user1)
        url = reverse('blogpost-retrieve-update-destroy', kwargs={'pk': self.post1.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(BlogPost.objects.filter(id=self.post1.id).exists())
    
    def test_blogpost_delete_by_non_author(self):
        """Test that non-author cannot delete a blog post"""
        self.authenticate_user(self.user2)  # Different user
        url = reverse('blogpost-retrieve-update-destroy', kwargs={'pk': self.post1.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(BlogPost.objects.filter(id=self.post1.id).exists())
    
    def test_blogpost_delete_all_endpoint(self):
        """Test the custom delete all blog posts endpoint"""
        self.authenticate_user(self.user1)
        initial_count = BlogPost.objects.count()
        self.assertGreater(initial_count, 0)
        
        response = self.client.delete(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(BlogPost.objects.count(), 0)


class CategoryViewTest(APITestCase):
    """Test cases for Category API views"""
    
    def setUp(self):
        """Set up test data"""
        self.client = APIClient()
        
        # Create users
        self.regular_user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='testpassword123'
        )
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpassword123'
        )
        
        # Create categories
        self.category1 = Category.objects.create(name='Technology')
        self.category2 = Category.objects.create(name='Health')
        
        # URLs
        self.list_create_url = reverse('category-view-create')
    
    def get_tokens_for_user(self, user):
        """Get JWT tokens for a user"""
        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    
    def authenticate_user(self, user):
        """Authenticate a user by setting the authorization header"""
        tokens = self.get_tokens_for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens["access"]}')
    
    def test_category_list_requires_admin(self):
        """Test that listing categories requires admin access"""
        # Unauthenticated
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
        # Regular user
        self.authenticate_user(self.regular_user)
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_category_list_admin_access(self):
        """Test listing categories with admin access"""
        self.authenticate_user(self.admin_user)
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Categories view doesn't use pagination, so response.data should be a list
        categories_data = response.data
        if isinstance(categories_data, dict) and 'results' in categories_data:
            # If it's paginated, get the results
            categories_data = categories_data['results']
        
        # Check that we have at least the 2 categories we created in setUp
        self.assertGreaterEqual(len(categories_data), 2)
        # Check that our specific categories are in the response
        category_names = [cat['name'] for cat in categories_data]
        self.assertIn('Technology', category_names)
        self.assertIn('Health', category_names)
    
    def test_category_create_requires_admin(self):
        """Test that creating categories requires admin access"""
        data = {'name': 'New Category'}
        
        # Unauthenticated
        response = self.client.post(self.list_create_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
        # Regular user
        self.authenticate_user(self.regular_user)
        response = self.client.post(self.list_create_url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_category_create_admin_access(self):
        """Test creating categories with admin access"""
        self.authenticate_user(self.admin_user)
        data = {'name': 'New Category'}
        response = self.client.post(self.list_create_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], data['name'])
        self.assertTrue(response.data['slug'])
    
    def test_category_retrieve_detail(self):
        """Test retrieving a specific category (admin only)"""
        self.authenticate_user(self.admin_user)
        url = reverse('category-retrieve-update-destroy', kwargs={'pk': self.category1.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.category1.id)
    
    def test_category_update_admin(self):
        """Test updating a category (admin only)"""
        self.authenticate_user(self.admin_user)
        url = reverse('category-retrieve-update-destroy', kwargs={'pk': self.category1.id})
        data = {'name': 'Updated Technology'}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], data['name'])
    
    def test_category_update_regular_user(self):
        """Test that regular user cannot update category"""
        self.authenticate_user(self.regular_user)
        url = reverse('category-retrieve-update-destroy', kwargs={'pk': self.category1.id})
        data = {'name': 'Updated Technology'}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_category_delete_admin(self):
        """Test deleting a category (admin only)"""
        self.authenticate_user(self.admin_user)
        url = reverse('category-retrieve-update-destroy', kwargs={'pk': self.category1.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Category.objects.filter(id=self.category1.id).exists())
    
    def test_category_delete_regular_user(self):
        """Test that regular user cannot delete category"""
        self.authenticate_user(self.regular_user)
        url = reverse('category-retrieve-update-destroy', kwargs={'pk': self.category1.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Category.objects.filter(id=self.category1.id).exists())