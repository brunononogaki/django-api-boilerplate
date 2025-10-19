#!/bin/bash

# Deploy script for production environment

set -e  # Exit on any error

echo "🚀 Starting production deployment..."

# Check if .env.production exists
if [ ! -f .env.production ]; then
    echo "❌ Error: .env.production file not found!"
    echo "Please copy .env.production.example to .env.production and configure it."
    exit 1
fi

# Load environment variables
source .env.production

echo "📦 Building Docker images..."
docker compose build --no-cache

echo "🗄️ Starting database and redis..."
docker compose up -d db redis

echo "⏳ Waiting for database to be ready..."
sleep 10

echo "🔄 Running database migrations..."
docker compose run --rm web python manage.py migrate

echo "👤 Creating superuser (if it doesn't exist)..."
docker compose run --rm web python manage.py create_superuser_from_env

echo "📦 Collecting static files..."
docker compose run --rm web python manage.py collectstatic --noinput

echo "🌐 Starting all services..."
docker compose up -d

echo "🔍 Checking service health..."
sleep 30

# Check if services are running
if docker compose ps | grep -q "Up"; then
    echo "✅ Deployment successful!"
    echo ""
    echo "🌐 Your API is now running at:"
    echo "   - HTTP: http://localhost"
    echo "   - Admin: http://localhost/admin"
    echo "   - API: http://localhost/api"
    echo ""
    echo "📊 To view logs: docker compose logs -f"
    echo "🛑 To stop: docker compose down"
else
    echo "❌ Some services failed to start. Check logs with: docker compose logs"
    exit 1
fi