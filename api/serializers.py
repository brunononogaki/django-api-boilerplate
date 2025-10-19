from rest_framework import serializers
from .models import BlogPost, Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']
    
class BlogPostSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()  # Custom fields
    category = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()  # Image URL field

    # Sample validation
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
        
    def get_image_url(self, obj):
        """Return the full URL for the image if it exists."""
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None
        
    class Meta:
        model = BlogPost
        fields = ['id', 'title', 'content', 'image', 'image_url', 'author', 'created_at', 'updated_at', 'category']
        extra_kwargs = {
            'image': {'write_only': True},  # Image field only for uploads
        }