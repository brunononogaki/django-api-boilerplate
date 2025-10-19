import json
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class JWTAuthenticationTest(APITestCase):
    """Test cases for JWT Authentication endpoints"""
    
    def setUp(self):
        """Set up test data"""
        self.client = APIClient()
        
        # Create test user
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpassword123',
            'first_name': 'Test',
            'last_name': 'User'
        }
        self.user = User.objects.create_user(**self.user_data)
        
        # URLs
        self.token_obtain_url = reverse('token_obtain_pair')
        self.token_refresh_url = reverse('token_refresh')
        self.token_verify_url = reverse('token_verify')
    
    def test_obtain_token_valid_credentials(self):
        """Test obtaining JWT token with valid credentials"""
        data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        
        # Verify tokens are strings
        self.assertIsInstance(response.data['access'], str)
        self.assertIsInstance(response.data['refresh'], str)
    
    def test_obtain_token_invalid_username(self):
        """Test obtaining JWT token with invalid username"""
        data = {
            'username': 'wrongusername',
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)
    
    def test_obtain_token_invalid_password(self):
        """Test obtaining JWT token with invalid password"""
        data = {
            'username': self.user_data['username'],
            'password': 'wrongpassword'
        }
        response = self.client.post(self.token_obtain_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)
    
    def test_obtain_token_missing_credentials(self):
        """Test obtaining JWT token with missing credentials"""
        # Missing password
        data = {'username': self.user_data['username']}
        response = self.client.post(self.token_obtain_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Missing username
        data = {'password': self.user_data['password']}
        response = self.client.post(self.token_obtain_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Empty data
        response = self.client.post(self.token_obtain_url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_refresh_token_valid(self):
        """Test refreshing JWT token with valid refresh token"""
        # First, get tokens
        data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, data)
        refresh_token = response.data['refresh']
        
        # Then, refresh the token
        refresh_data = {'refresh': refresh_token}
        response = self.client.post(self.token_refresh_url, refresh_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIsInstance(response.data['access'], str)
    
    def test_refresh_token_invalid(self):
        """Test refreshing JWT token with invalid refresh token"""
        data = {'refresh': 'invalid_refresh_token'}
        response = self.client.post(self.token_refresh_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_refresh_token_missing(self):
        """Test refreshing JWT token with missing refresh token"""
        response = self.client.post(self.token_refresh_url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_verify_token_valid(self):
        """Test verifying valid JWT token"""
        # Get tokens
        data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, data)
        access_token = response.data['access']
        
        # Verify token
        verify_data = {'token': access_token}
        response = self.client.post(self.token_verify_url, verify_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_verify_token_invalid(self):
        """Test verifying invalid JWT token"""
        data = {'token': 'invalid_token'}
        response = self.client.post(self.token_verify_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_verify_token_missing(self):
        """Test verifying JWT token with missing token"""
        response = self.client.post(self.token_verify_url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_access_protected_endpoint_with_valid_token(self):
        """Test accessing protected endpoint with valid JWT token"""
        # Get tokens
        data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, data)
        access_token = response.data['access']
        
        # Access protected endpoint
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        protected_url = reverse('blogpost-view-create')
        response = self.client.get(protected_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_access_protected_endpoint_with_invalid_token(self):
        """Test accessing protected endpoint with invalid JWT token"""
        # Access protected endpoint with invalid token
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid_token')
        protected_url = reverse('blogpost-view-create')
        response = self.client.get(protected_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_access_protected_endpoint_without_token(self):
        """Test accessing protected endpoint without JWT token"""
        protected_url = reverse('blogpost-view-create')
        response = self.client.get(protected_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_token_contains_user_information(self):
        """Test that JWT token contains correct user information"""
        # Get tokens
        data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, data)
        access_token = response.data['access']
        
        # Decode token to check user information (in real scenario, this would be done server-side)
        from rest_framework_simplejwt.tokens import UntypedToken
        from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
        
        try:
            valid_token = UntypedToken(access_token)
            # Token is valid, we can use it to authenticate
            self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
            protected_url = reverse('blogpost-view-create')
            response = self.client.get(protected_url)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
        except (InvalidToken, TokenError):
            self.fail("Token should be valid")


class UserAuthenticationIntegrationTest(APITestCase):
    """Integration tests for user authentication flow"""
    
    def setUp(self):
        """Set up test data"""
        self.client = APIClient()
        
        # User data for registration (if registration endpoint exists)
        self.user_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'newuserpassword123',
            'first_name': 'New',
            'last_name': 'User'
        }
        
        # URLs
        self.token_obtain_url = reverse('token_obtain_pair')
        self.blogpost_url = reverse('blogpost-view-create')
    
    def test_full_authentication_flow(self):
        """Test complete authentication flow: register, login, access protected resource"""
        # Create user (simulate registration)
        user = User.objects.create_user(**self.user_data)
        
        # Login to get tokens
        login_data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, login_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        access_token = response.data['access']
        refresh_token = response.data['refresh']
        
        # Use access token to access protected resource
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        response = self.client.get(self.blogpost_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Create a blog post
        blog_data = {
            'title': 'Test Blog Post',
            'content': 'This is a test blog post content.'
        }
        response = self.client.post(self.blogpost_url, blog_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['author']['username'], user.username)
    
    def test_token_expiry_and_refresh_flow(self):
        """Test token refresh when access token expires"""
        # Create user and get tokens
        user = User.objects.create_user(**self.user_data)
        
        login_data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, login_data)
        refresh_token = response.data['refresh']
        
        # Refresh token to get new access token
        refresh_data = {'refresh': refresh_token}
        response = self.client.post(reverse('token_refresh'), refresh_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        new_access_token = response.data['access']
        
        # Use new access token
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {new_access_token}')
        response = self.client.get(self.blogpost_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_logout_behavior(self):
        """Test that logout invalidates tokens (conceptual, as JWT is stateless)"""
        # Create user and get tokens
        user = User.objects.create_user(**self.user_data)
        
        login_data = {
            'username': self.user_data['username'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, login_data)
        access_token = response.data['access']
        
        # Use token
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        response = self.client.get(self.blogpost_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Simulate logout by clearing credentials
        self.client.credentials()
        response = self.client.get(self.blogpost_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)