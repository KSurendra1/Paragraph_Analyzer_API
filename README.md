# Django Paragraph Processing API

A production-ready Django 5.x application with Django Rest Framework, featuring user management, paragraph processing with word frequency analysis, and asynchronous task processing using Celery.

## Features

### 🔐 Authentication & User Management
- Custom UUID-based user model with JWT authentication
- User registration and login endpoints
- Secure password validation and email uniqueness

### 📝 Paragraph Processing
- Submit multiple paragraphs (separated by double newlines)
- Asynchronous word tokenization and frequency counting
- Per-user word frequency tracking
- Search paragraphs by word frequency (top 10 results)

### ⚡ Async Processing
- Celery workers for background paragraph processing
- Celery Beat scheduler for maintenance tasks
- Redis as message broker and result backend

### 🐳 Docker Integration
- Complete Docker Compose setup with all services
- PostgreSQL database with proper health checks
- Redis for caching and task queuing
- Separate containers for web, workers, and scheduler

### 📚 API Documentation
- Interactive Swagger UI at `/api/docs/`
- ReDoc documentation at `/api/redoc/`
- Complete OpenAPI schema generation

## Tech Stack

- **Framework**: Django 5.x + Django REST Framework
- **Database**: PostgreSQL with optimized indexes
- **Cache/Queue**: Redis
- **Task Queue**: Celery + Celery Beat
- **Authentication**: JWT using djangorestframework-simplejwt
- **Documentation**: drf-spectacular
- **Containerization**: Docker + Docker Compose

## Project Structure

```
django_project/
├── apps/
│   ├── users/              # User management app
│   │   ├── models.py       # Custom user model
│   │   ├── serializers.py  # User serializers
│   │   ├── views.py        # Authentication endpoints
│   │   └── urls.py
│   └── paragraphs/         # Paragraph processing app
│       ├── models.py       # Paragraph and word frequency models
│       ├── serializers.py  # Paragraph serializers
│       ├── views.py        # Paragraph endpoints
│       ├── tasks.py        # Celery tasks
│       └── urls.py
├── config/
│   ├── settings.py         # Django settings
│   ├── urls.py            # URL configuration
│   ├── celery.py          # Celery configuration
│   ├── wsgi.py
│   └── asgi.py
├── requirements/
│   ├── base.txt           # Base requirements
│   └── production.txt     # Production requirements
├── docker-compose.yml     # Docker services configuration
├── Dockerfile            # Application container
├── .env                  # Environment variables
└── README.md
```

## Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed
- Git (for cloning the repository)

### 1. Clone and Setup
```bash
git clone <repository-url>
cd django_project
cp .env.example .env
```

### 2. Start All Services
```bash
# Build and start all services
docker-compose up --build

# Or run in background
docker-compose up --build -d
```

### 3. Initialize Database
```bash
# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser (optional)
docker-compose exec web python manage.py createsuperuser
```

### 4. Access the Application
- **API Base URL**: http://localhost:8000/api/
- **API Documentation**: http://localhost:8000/api/docs/
- **Admin Interface**: http://localhost:8000/admin/

## API Endpoints

### Authentication
```http
POST /api/users/register/
POST /api/users/login/
```

### Paragraphs
```http
POST /api/paragraphs/submit/
GET  /api/paragraphs/search/?word=<word>
GET  /api/paragraphs/list/
```

### API Examples

#### 1. User Registration
```bash
curl -X POST http://localhost:8000/api/users/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "date_of_birth": "1990-01-01",
    "password": "securepassword123",
    "password_confirm": "securepassword123"
  }'
```

#### 2. User Login
```bash
curl -X POST http://localhost:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

#### 3. Submit Paragraphs
```bash
curl -X POST http://localhost:8000/api/paragraphs/submit/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "content": "This is the first paragraph with some words.\n\nThis is the second paragraph with different words.\n\nThis is the third paragraph with more words."
  }'
```

#### 4. Search Paragraphs
```bash
curl -X GET "http://localhost:8000/api/paragraphs/search/?word=paragraph" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Development Setup

### Without Docker (Local Development)

1. **Setup Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install Dependencies**
```bash
pip install -r requirements/base.txt
```

3. **Setup Database**
```bash
# Install PostgreSQL locally or use Docker for DB only
docker run --name postgres-dev -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres:15

# Install Redis
docker run --name redis-dev -p 6379:6379 -d redis:7-alpine
```

4. **Environment Variables**
```bash
cp .env.example .env
# Edit .env with your local database settings
```

5. **Run Migrations**
```bash
python manage.py migrate
python manage.py createsuperuser
```

6. **Start Services**
```bash
# Terminal 1: Django server
python manage.py runserver

# Terminal 2: Celery worker
celery -A config worker --loglevel=info

# Terminal 3: Celery beat
celery -A config beat --loglevel=info
```

## Database Models

### User Model
- `id`: UUID primary key
- `name`: Full name
- `email`: Unique email address
- `date_of_birth`: Date of birth
- `created_at`/`updated_at`: Timestamps

### Paragraph Model
- `id`: UUID primary key
- `user`: Foreign key to User
- `content`: Original text content
- `word_count`: Total words in paragraph
- `processed`: Processing status flag
- Timestamps and indexes for performance

### Word Frequency Models
- **WordFrequency**: Per-user word frequency tracking
- **ParagraphWordFrequency**: Per-paragraph word frequency for search

## Performance Optimizations

### Database Indexes
- User email and creation date indexes
- Word frequency indexes for fast search
- Paragraph processing status indexes
- Composite indexes for complex queries

### Caching Strategy
- Redis for Celery task queuing
- Database query optimization with select_related
- Efficient word tokenization and counting

### Async Processing
- Background paragraph processing with Celery
- Non-blocking API responses
- Scheduled cleanup tasks for old data

## Production Deployment

### Environment Variables
Create a production `.env` file with secure values:

```env
DEBUG=False
SECRET_KEY=your-production-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Use production database credentials
DB_NAME=production_db
DB_USER=production_user
DB_PASSWORD=secure-password
DB_HOST=your-db-host

# Production Redis
REDIS_URL=redis://your-redis-host:6379/0
```

### Docker Production
```bash
# Build for production
docker-compose -f docker-compose.prod.yml up --build -d

# Run migrations
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Collect static files
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
```

## Monitoring & Maintenance

### Health Checks
- Database connectivity checks
- Redis connectivity checks  
- Celery worker status monitoring

### Scheduled Tasks
- Daily cleanup of old paragraphs (configurable retention period)
- Word frequency recalculation if needed
- Database maintenance tasks

### Logging
- Comprehensive logging for all operations
- Celery task logging and monitoring
- Error tracking and alerting capabilities

## Testing

```bash
# Run tests
python manage.py test

# With coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

## Security Features

- JWT token authentication with refresh tokens
- Password validation and encryption
- CORS configuration for frontend integration
- SQL injection prevention through ORM
- XSS protection headers
- CSRF protection for state-changing operations

## API Rate Limiting & Pagination

The API includes built-in pagination (20 items per page) and can be extended with rate limiting for production use.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes following PEP8 standards
4. Add tests for new functionality
5. Submit a pull request with detailed description

## License

This project is licensed under the MIT License. See LICENSE file for details.