#!/bin/bash

# Development setup script

set -e  # Exit on any error

echo "🛠️ Starting development environment..."

echo "📦 Building Docker images..."
docker compose -f docker-compose.dev.yml build

echo "🗄️ Starting database and redis..."
docker compose -f docker-compose.dev.yml up -d db redis

echo "⏳ Waiting for database to be ready..."
sleep 10

echo "🔄 Running database migrations..."
docker compose -f docker-compose.dev.yml run --rm web python manage.py migrate

echo "👤 Creating development superuser..."
docker compose -f docker-compose.dev.yml run --rm web python manage.py create_superuser_from_env

echo "📊 Creating sample data..."
docker compose -f docker-compose.dev.yml run --rm web python manage.py shell -c "
from api.models import Category, BlogPost
from django.contrib.auth import get_user_model

User = get_user_model()
admin = User.objects.get(username='admin')

# Create categories
tech_cat, _ = Category.objects.get_or_create(name='Technology')
health_cat, _ = Category.objects.get_or_create(name='Health')

# Create sample posts
if not BlogPost.objects.exists():
    BlogPost.objects.create(
        title='Welcome to MyAPI',
        content='This is a sample blog post created during development setup.',
        author=admin,
        category=tech_cat
    )
    BlogPost.objects.create(
        title='Getting Started Guide',
        content='Here you can learn how to use this API effectively.',
        author=admin,
        category=tech_cat
    )
    print('Sample data created successfully')
else:
    print('Sample data already exists')
"

echo "🌐 Starting development server..."
docker compose -f docker-compose.dev.yml up -d web

echo "✅ Development environment ready!"
echo ""
echo "🌐 Your development API is running at:"
echo "   - HTTP: http://localhost:8000"
echo "   - Admin: http://localhost:8000/admin (check .env.development for credentials)"
echo "   - API: http://localhost:8000/api"
echo ""
echo "📊 To view logs: docker compose -f docker-compose.dev.yml logs -f"
echo "🛑 To stop: docker compose -f docker-compose.dev.yml down"