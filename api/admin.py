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
    list_display = ('title', 'author', 'created_at', 'updated_at')
    search_fields = ('title', 'content')
    list_filter = ('created_at', 'updated_at', 'author')
    readonly_fields = ('id', 'created_at', 'updated_at',)
    
    # Fields that will appear in the form
    fields = ('id', 'title', 'content', 'author', 'created_at', 'updated_at', 'category')


# Register Category
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')

    # Fields that will appear in the form
    fields = ('name', 'slug')
