from django.urls import path
from . import views 
from rest_framework_simplejwt.views import (TokenObtainPairView, TokenRefreshView, TokenVerifyView)

urlpatterns = [
    path('blogposts/', views.BlogPostListCreate.as_view(), name='blogpost-view-create'),
    path('blogposts/<uuid:pk>/', views.BlogPostRetrieveUpdateDestroy.as_view(), name='blogpost-retrieve-update-destroy'),

    path('category/', views.CategoryListCreate.as_view(), name='category-view-create'),
    path('category/<int:pk>/', views.CategoryRetrieveUpdateDestroy.as_view(), name='category-retrieve-update-destroy'),

    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/verify/', TokenVerifyView.as_view(), name='token_verify'),
] 