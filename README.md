# FastAPI with PostgreSQL and Yoyo Migrations

A well-organized FastAPI project with PostgreSQL database and Yoyo migrations for database schema management.

## Features

- **FastAPI**: Modern, fast web framework for building APIs
- **PostgreSQL**: Robust, open-source database
- **Yoyo Migrations**: Simple database migration tool
- **Docker Compose**: Easy development environment setup
- **Automatic Migrations**: Database migrations are applied automatically on application startup
- **Well-organized Structure**: Clean directory organization
- **Comprehensive Testing**: Unit tests with pytest
- **Health Checks**: Built-in health monitoring endpoints

## Project Structure

```
python-project/
├── src/                    # Application source code
│   ├── __init__.py
│   ├── main.py            # FastAPI application entry point
│   ├── config.py          # Configuration management
│   ├── database.py        # Database connection and migration management
│   ├── models.py          # Pydantic models
│   └── routes/            # API route handlers
│       ├── __init__.py
│       ├── health.py      # Health check endpoints
│       └── users.py       # User management endpoints
├── test/                  # Test files
│   ├── __init__.py
│   ├── conftest.py        # Pytest configuration
│   ├── test_health.py     # Health endpoint tests
│   └── test_users.py      # User endpoint tests
├── resources/             # Application resources
│   └── migrations/        # Yoyo migration files
│       ├── 001_create_users_table.sql
│       └── 002_add_user_profiles_table.sql
├── docker/                # Docker configuration
│   └── Dockerfile         # Application Dockerfile
├── docker-compose.yml     # Docker Compose configuration
├── requirements.txt       # Python dependencies
├── env.example           # Environment variables example
├── .gitignore            # Git ignore rules
└── README.md             # Project documentation
```

## Prerequisites

- Python 3.11+
- Docker and Docker Compose
- PostgreSQL (if running locally)

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd python-project
   ```

2. **Start the application**
   ```bash
   docker-compose up --build
   ```

   This will:
   - Start PostgreSQL database
   - Build and start the FastAPI application
   - Apply database migrations automatically
   - Make the API available at `http://localhost:8000`

3. **Access the API**
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health
   - Root Endpoint: http://localhost:8000/

### Local Development

1. **Set up environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Set up database**
   ```bash
   # Start PostgreSQL (using Docker)
   docker-compose up postgres -d
   
   # Or use your local PostgreSQL instance
   # Update DATABASE_URL in your .env file if using different credentials
   ```

3. **Create environment file**
   ```bash
   cp env.example .env
   # Edit .env with your database configuration
   ```

4. **Run the application**
   ```bash
   python -m uvicorn src.main:app --reload
   ```

## API Endpoints

### Health Check
- `GET /health` - Application health status

### Users
- `GET /api/v1/users` - Get all users
- `GET /api/v1/users/{user_id}` - Get specific user
- `POST /api/v1/users` - Create new user
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user

## Database Migrations

### How Migrations Work

1. **Automatic Application**: Migrations are applied automatically when the application starts
2. **SQL Format**: Migrations are written in SQL format for maximum flexibility
3. **Version Control**: Each migration is versioned and tracked

### Creating New Migrations

1. **Create SQL file** in `resources/migrations/` with format: `XXX_description.sql`
2. **Write SQL** for the migration (up and down migrations)
3. **Restart application** to apply the migration

Example migration file:
```sql
-- Migration: 003_add_user_roles.sql

-- Up migration
CREATE TABLE user_roles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    role_name VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Down migration
-- DROP TABLE user_roles;
```

## Testing

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest test/test_users.py
```

### Test Structure
- `test/conftest.py` - Pytest fixtures and configuration
- `test/test_health.py` - Health endpoint tests
- `test/test_users.py` - User management tests

## Configuration

### Environment Variables

Create a `.env` file based on `env.example`:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/postgres

# Application Configuration
APP_NAME=FastAPI App
ENVIRONMENT=development
DEBUG=true

# API Configuration
API_PREFIX=/api/v1
```

### Docker Configuration

The `docker-compose.yml` file configures:
- PostgreSQL database with health checks
- FastAPI application with automatic restart
- Volume mounts for development
- Network configuration

## Development

### Adding New Routes

1. Create a new file in `src/routes/`
2. Define your router with endpoints
3. Import and include the router in `src/main.py`

### Adding New Models

1. Add Pydantic models to `src/models.py`
2. Create corresponding database tables via migrations
3. Update route handlers to use the new models

### Database Operations

Use the `db_manager` from `src/database.py`:

```python
from src.database import db_manager

# Execute queries
with db_manager.get_cursor() as cursor:
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
```

## Production Deployment

### Security Considerations

1. **Environment Variables**: Use secure environment variables for production
2. **Database**: Use managed PostgreSQL service
3. **Passwords**: Implement proper password hashing
4. **CORS**: Configure CORS appropriately for production
5. **HTTPS**: Use HTTPS in production

### Docker Production

```bash
# Build production image
docker build -f docker/Dockerfile -t fastapi-app .

# Run with production settings
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://postgres:postgres@your_db_host:5432/postgres \
  -e ENVIRONMENT=production \
  fastapi-app
```

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check if PostgreSQL is running
   - Verify DATABASE_URL in environment
   - Ensure database exists

2. **Migration Errors**
   - Check migration SQL syntax
   - Verify database permissions
   - Review migration logs

3. **Docker Issues**
   - Rebuild containers: `docker-compose build --no-cache`
   - Clean up volumes: `docker-compose down -v`
   - Check container logs: `docker-compose logs`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License. 