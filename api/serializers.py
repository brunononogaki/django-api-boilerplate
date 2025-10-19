from rest_framework import serializers
from .models import BlogPost, Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']
    
class BlogPostSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()  # Custom fields
    category = serializers.SerializerMethodField()

    # Sampla validation
    def validate_title(self, value):
        if len(value) < 5:
            raise serializers.ValidationError("Title must be at least 5 characters")
        return value
        
    def get_author(self, obj):
        if obj.author:
            return {
                'id': str(obj.author.id),  # Convert UUID to string
                'username': obj.author.username
            }
        return None

    def get_category(self, obj):
        if obj.category:
            return {
                'id': obj.category.id,
                'name': obj.category.name
            }
        return None
        
    class Meta:
        model = BlogPost
        fields = ['id', 'title', 'content', 'author', 'created_at', 'updated_at', 'category']