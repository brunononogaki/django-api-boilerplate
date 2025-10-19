# Django API Boilerplate - Makefile
# Comandos para facilitar o desenvolvimento e deploy

.PHONY: help dev-build dev-up dev-down dev-logs prod-build prod-up prod-down prod-logs test clean

# Default target
help:
	@echo "Django API Boilerplate - Comandos Disponíveis:"
	@echo ""
	@echo "Desenvolvimento:"
	@echo "  make dev-setup     - Setup completo do ambiente de desenvolvimento"
	@echo "  make dev-build     - Build das imagens para desenvolvimento"
	@echo "  make dev-up        - Subir serviços de desenvolvimento"
	@echo "  make dev-down      - Parar serviços de desenvolvimento"
	@echo "  make dev-logs      - Ver logs de desenvolvimento"
	@echo "  make dev-shell     - Abrir shell Django no container"
	@echo ""
	@echo "Produção:"
	@echo "  make prod-deploy   - Deploy completo em produção"
	@echo "  make prod-build    - Build das imagens para produção"
	@echo "  make prod-up       - Subir serviços de produção"
	@echo "  make prod-down     - Parar serviços de produção"
	@echo "  make prod-logs     - Ver logs de produção"
	@echo ""
	@echo "Testes e Utilitários:"
	@echo "  make test          - Executar todos os testes"
	@echo "  make test-cov      - Executar testes com coverage"
	@echo "  make migrate       - Executar migrações"
	@echo "  make superuser     - Criar superuser"
	@echo "  make clean         - Limpar containers e volumes"

# Development commands
dev-setup:
	@echo "🛠️ Configurando ambiente de desenvolvimento..."
	@chmod +x scripts/*.sh
	@./scripts/dev-setup.sh

dev-build:
	@echo "📦 Building development images..."
	@docker-compose -f docker-compose.dev.yml build

dev-up:
	@echo "🚀 Starting development services..."
	@docker-compose -f docker-compose.dev.yml up -d

dev-down:
	@echo "🛑 Stopping development services..."
	@docker-compose -f docker-compose.dev.yml down

dev-logs:
	@echo "📊 Development logs:"
	@docker-compose -f docker-compose.dev.yml logs -f

dev-shell:
	@echo "🐚 Opening Django shell..."
	@docker-compose -f docker-compose.dev.yml exec web python manage.py shell

# Production commands
prod-deploy:
	@echo "🚀 Deploying to production..."
	@chmod +x scripts/*.sh
	@./scripts/deploy.sh

prod-build:
	@echo "📦 Building production images..."
	@docker-compose build

prod-up:
	@echo "🚀 Starting production services..."
	@docker-compose up -d

prod-down:
	@echo "🛑 Stopping production services..."
	@docker-compose down

prod-logs:
	@echo "📊 Production logs:"
	@docker-compose logs -f

# Testing and utilities
test:
	@echo "🧪 Running tests..."
	@docker-compose -f docker-compose.dev.yml run --rm web python manage.py test

test-cov:
	@echo "🧪 Running tests with coverage..."
	@docker-compose -f docker-compose.dev.yml run --rm web coverage run --source='.' manage.py test
	@docker-compose -f docker-compose.dev.yml run --rm web coverage report

migrate:
	@echo "🔄 Running migrations..."
	@docker-compose -f docker-compose.dev.yml run --rm web python manage.py migrate

superuser:
	@echo "👤 Creating superuser..."
	@docker-compose -f docker-compose.dev.yml run --rm web python manage.py createsuperuser

# Cleanup
clean:
	@echo "🧹 Cleaning up containers and volumes..."
	@docker-compose -f docker-compose.dev.yml down -v
	@docker-compose down -v
	@docker system prune -f

# Database operations
db-backup:
	@echo "💾 Backing up database..."
	@docker-compose exec db pg_dump -U myapi_user myapi > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "Backup created: backup_$(shell date +%Y%m%d_%H%M%S).sql"

db-restore:
	@echo "📥 Restoring database from backup..."
	@echo "Usage: make db-restore BACKUP_FILE=backup_file.sql"
	@docker-compose exec -T db psql -U myapi_user myapi < $(BACKUP_FILE)

# Check services health
health:
	@echo "🔍 Checking services health..."
	@docker-compose ps