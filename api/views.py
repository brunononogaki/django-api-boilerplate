from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, IsAdminUser
from .models import BlogPost, Category
from .serializers import BlogPostSerializer, CategorySerializer
from .permissions import IsAuthorOrReadOnly 
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

# For more specific pagination if you want to override the default configured in settings.rest_framework
class BlogPostPagination(PageNumberPagination):
    page_size = 2

    
class BlogPostListCreate(generics.ListCreateAPIView):
    queryset = BlogPost.objects.all()
    serializer_class = BlogPostSerializer
    permission_classes = [IsAuthenticated, ]
    pagination_class = BlogPostPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    # # Implementing optional query based on title
    # def get_queryset(self):
    #     queryset = BlogPost.objects.all()
    #     title = self.request.query_params.get('title', None)
    #     if title is not None:
    #         queryset = queryset.filter(title__icontains=title)
    #     return queryset
    # Filtros exatos
    filterset_fields = ['author', 'category']
    
    # Busca por texto (OR entre os campos)
    search_fields = ['title', 'content']
    
    # Campos para ordenação
    ordering_fields = ['updated_at', 'title']
    ordering = ['-updated_at']  # Padrão: mais recente primeiro
        
    # Associate the user when saving a post
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
    
    # Implementation of a more specific function
    def delete(self, request, *args, **kwargs):
        BlogPost.objects.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
class BlogPostRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = BlogPost.objects.all()
    serializer_class = BlogPostSerializer
    lookup_field = 'pk'
    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
    
    
    
class CategoryListCreate(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser, ]
    
class CategoryRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = 'pk'
    permission_classes = [IsAdminUser, ]
        