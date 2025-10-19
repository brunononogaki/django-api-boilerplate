# Django API Boilerplate 🚀

A complete, production-ready boilerplate for Django REST Framework APIs with Docker, PostgreSQL, Redis, Nginx, and JWT Authentication.

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────┐    ┌─────────────────┐
│     Nginx       │────│   Django     │────│   PostgreSQL    │
│  (Proxy/SSL)    │    │    (API)     │    │   (Database)    │
└─────────────────┘    └──────────────┘    └─────────────────┘
                              │
                       ┌──────────────┐
                       │    Redis     │
                       │   (Cache)    │
                       └──────────────┘
```

## 🛠️ Technologies

- **Django 5.2.7** + **Django REST Framework 3.16.1**
- **PostgreSQL 15** (database)
- **Redis 7** (cache and sessions - production only)
- **Nginx** (reverse proxy and static file serving)
- **JWT Authentication** (token-based authentication)
- **Docker & Docker Compose** (containerization)
- **Gunicorn** (WSGI server for production)

## 🚀 Quick Start

### Development (Local Setup)

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd django-api-boilerplate
   ```
2. **Create file .env.development:**
   ```bash
   cp .env.development.example .env.development

   # Edit .env.development with your configurations
   ```

3. **Create a Virtual Environment:**
   ```bash
   python -m venv .venv
   .venv/Scripts/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirement.txt
   ```

5. **Start Server:**
   ```bash
   python manage.py runserver
   ```

6. **Access the application:**
   - API: http://localhost:8000/api
   - Admin: http://localhost:8000/admin (credentials in .env.development)


### Pre-Production (Docker without NGINX)

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd django-api-boilerplate
   ```

2. **Create file .env.development:**
   ```bash
   cp .env.development.example .env.development

   # Edit .env.development with your configurations
   ```

3. **Set up development environment:**
   ```bash
   ./dev-setup.sh
   ```

4. **Access the application:**
   - API: http://localhost:8000/api
   - Admin: http://localhost:8000/admin (credentials in .env.development)

### Production (Docker with NGINX)

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd django-api-boilerplate
   ```

2. **Create file .env.development:**
   ```bash
   cp .env.production.example .env.production

   # Edit .env.production with your configurations
   ```

3. **Deploy:**
   ```bash
   ./deploy.sh
   ```

4. **Access the application:**
   - API: http://localhost/api
   - Admin: http://localhost/admin

## 📁 Project Structure

```
django-api-boilerplate/
├── api/                          # Main API app
│   ├── models.py                 # Models (MyUser, BlogPost, Category)
│   ├── serializers.py            # DRF Serializers
│   ├── views.py                  # API Views
│   ├── permissions.py            # Custom permissions
│   ├── urls.py                   # API URLs
│   ├── management/               # Custom Django commands
│   │   └── commands/
│   │       └── create_superuser_from_env.py
│   └── tests/                    # Complete test suite (83 tests)
│       ├── test_models.py
│       ├── test_serializers.py
│       ├── test_permissions.py
│       ├── test_views.py
│       └── test_authentication.py
├── my_api_project/               # Django configuration
│   ├── settings/                 # Modular settings
│   │   ├── __init__.py          # Main settings (consolidated)
│   │   ├── environment.py
│   │   ├── databases.py
│   │   ├── production.py        # Production-specific settings
│   │   └── ...
│   ├── urls.py
│   └── wsgi.py
├── docker/                       # Docker configurations
│   ├── nginx/                    # Nginx configuration
│   └── postgres/                 # PostgreSQL scripts
├── deploy.sh                     # Production deployment script
├── dev-setup.sh                  # Development setup script
├── Dockerfile                    # Optimized Dockerfile
├── docker-compose.yml            # Production
├── docker-compose.dev.yml        # Development
├── .env.development              # Development environment variables
├── .env.production               # Production environment variables
├── .env.development.example      # Development template
├── .env.production.example       # Production template
└── requirements.txt              # Python dependencies
```

## 🔧 Configuration

### Implemented Features

#### 🔐 JWT Authentication
- Login/refresh/verify endpoints
- Authentication middleware
- Custom permissions

#### 📊 API Features
- **Complete CRUD** for BlogPosts and Categories
- **Image upload support** for blog posts (stored in `/media/blog_images/`)
- **Advanced filtering** (author, category, text search)
- **Configurable pagination**
- **Multi-field ordering**
- **Custom validations**

#### 🛡️ Security
- Nginx rate limiting
- Security headers
- CORS configured
- Object-level permissions

#### 🎯 Performance
- Redis cache configured (production)
- Gzip compression
- Optimized static files
- Health checks

## 🧪 Tests

### Development (Local Setup)

Run the complete test suite:

```bash
# All tests (83 tests)
python manage.py test -v 2
```

### Production (Containers)

Run the complete test suite:

```bash
# All tests (83 tests)
docker compose run --rm web python manage.py test

# Specific tests
docker compose run --rm web python manage.py test api.tests.test_models
docker compose run --rm web python manage.py test api.tests.test_views
```

## 📚 API Endpoints

### Authentication
```
POST /api/auth/token/           # Login (get tokens)
POST /api/auth/refresh/         # Refresh access token
POST /api/auth/verify/          # Verify token
```

### Blog Posts
```
GET    /api/blogposts/          # List posts (with filters)
POST   /api/blogposts/          # Create post
GET    /api/blogposts/{id}/     # Post details
PUT    /api/blogposts/{id}/     # Update post
DELETE /api/blogposts/{id}/     # Delete post
```

### Categories (Admin only)
```
GET    /api/category/           # List categories
POST   /api/category/           # Create category
GET    /api/category/{id}/      # Category details
PUT    /api/category/{id}/      # Update category
DELETE /api/category/{id}/      # Delete category
```

### Available Filters
```
# Usage examples:
GET /api/blogposts/?author=uuid              # By author
GET /api/blogposts/?category=1               # By category
GET /api/blogposts/?search=django            # Text search
GET /api/blogposts/?ordering=-updated_at     # Ordering
GET /api/blogposts/?page=2                   # Pagination
```

### 🖼️ Image Upload

#### Creating a post with image
```bash
# Using curl with multipart/form-data
curl -X POST http://localhost:8000/api/v1/blogposts/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "title=My Post with Image" \
  -F "content=This post has an image attached" \
  -F "image=@/path/to/your/image.jpg"
```

#### Response with image
```json
{
  "id": "uuid-here",
  "title": "My Post with Image",
  "content": "This post has an image attached",
  "image": "/media/blog_images/2025/10/19/uuid-filename.jpg",
  "image_url": "http://localhost:8000/media/blog_images/2025/10/19/uuid-filename.jpg",
  "author": {"id": "uuid", "username": "author"},
  "category": null,
  "created_at": "2025-10-19T12:00:00Z",
  "updated_at": "2025-10-19T12:00:00Z"
}
```

#### Image Storage Structure
```
media/
└── blog_images/
    └── 2025/
        └── 10/
            └── 19/
                ├── uuid1.jpg
                ├── uuid2.png
                └── uuid3.webp
```

#### Supported Formats
- **Images**: JPG, JPEG, PNG, GIF, WebP
- **Auto-naming**: UUID + original extension
- **Path structure**: `/media/blog_images/YYYY/MM/DD/uuid.ext`
- **Auto-cleanup**: Images deleted when post is deleted or updated

#### Image Management
```bash
# Clean up orphaned images (manual)
python manage.py cleanup_images

# Dry run (see what would be deleted)
python manage.py cleanup_images --dry-run

# Auto-cleanup occurs when:
# - BlogPost is deleted
# - BlogPost image is updated
# - New image replaces old one
```

## 📜 API Documentation

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/api/docs/ (interactive API testing)
- **ReDoc**: http://localhost:8000/api/redoc/ (clean documentation)
- **OpenAPI Schema**: http://localhost:8000/api/schema/ (raw JSON schema)

### How to Use
1. **Access Swagger UI**: Navigate to `/api/docs/`
2. **Generate a Token**: Use the /token route to generate a JWT Token
3. **Authenticate**: Click "Authorize" button and enter JWT token
4. **Test Endpoints**: Expand any endpoint and click "Try it out"
5. **View Examples**: See request/response examples automatically


## 🚢 Production Deployment

### Prerequisites
- Docker & Docker Compose
- Configured domain (optional)
- SSL certificates (optional)


### Useful Commands

```bash
# View logs
docker-compose logs -f

# Restart services
docker-compose restart

# Database backup
docker-compose exec db pg_dump -U myapi_user myapi > backup.sql

# Database restore
docker-compose exec -T db psql -U myapi_user myapi < backup.sql

# Run Django commands
docker-compose exec web python manage.py shell
docker-compose exec web python manage.py create_superuser_from_env

# Manual superuser creation (if needed)
docker-compose exec web python manage.py createsuperuser
```

## 🔍 Monitoring

### Health Checks
- `/health/` - Nginx status
- All services have configured health checks

### Logs
- Centralized logging via Docker
- Django logs in `/app/logs/`
- Configurable log levels

