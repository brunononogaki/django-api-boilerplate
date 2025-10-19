from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import MyUser, BlogPost, Category

# Register custom User with full Django Admin interface
@admin.register(MyUser)
class MyUserAdmin(UserAdmin):
    # Fields that will appear in the user list
    list_display = ('id', 'username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    
    # Fields for search
    search_fields = ('username', 'email', 'first_name', 'last_name')
    
    # Filters in the sidebar
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    
    # Organization of fields in the edit form
    fieldsets = UserAdmin.fieldsets + (
        ('UUID Info', {'fields': ('id',)}),  # Shows UUID (read-only)
    )
    
    # Read-only fields
    readonly_fields = ('id', 'date_joined', 'last_login')

# Register BlogPost
@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'has_image', 'created_at', 'updated_at')
    search_fields = ('title', 'content')
    list_filter = ('created_at', 'updated_at', 'author', 'category')
    readonly_fields = ('id', 'created_at', 'updated_at', 'image_preview')
    
    # Fields that will appear in the form
    fields = ('id', 'title', 'content', 'image', 'image_preview', 'author', 'category', 'created_at', 'updated_at')
    
    def has_image(self, obj):
        """Show if post has an image in the list view."""
        return bool(obj.image)
    has_image.boolean = True
    has_image.short_description = 'Has Image'
    
    def image_preview(self, obj):
        """Show image preview in the admin form."""
        if obj.image:
            file_size = obj.image.size if obj.image.size else 0
            file_size_mb = round(file_size / (1024 * 1024), 2)
            return (
                f'<div>'
                f'<img src="{obj.image.url}" style="max-height: 200px; max-width: 300px; border: 1px solid #ddd; padding: 5px;" />'
                f'<br><small>📁 {obj.image.name}</small>'
                f'<br><small>📏 {file_size_mb} MB</small>'
                f'</div>'
            )
        return "No image uploaded"
    image_preview.allow_tags = True
    image_preview.short_description = 'Image Preview'


# Register Category
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')

    # Fields that will appear in the form
    fields = ('name', 'slug')
