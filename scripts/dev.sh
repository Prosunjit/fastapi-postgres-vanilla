#!/bin/bash

# Development helper script for FastAPI project

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if Docker is running
check_docker() {
    if ! docker info >/dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
}

# Function to start the application
start_app() {
    print_status "Starting FastAPI application with Docker Compose..."
    check_docker
    docker-compose up --build
}

# Function to start the application in background
start_app_detached() {
    print_status "Starting FastAPI application in background..."
    check_docker
    docker-compose up --build -d
    print_status "Application started. Check logs with: docker-compose logs -f"
}

# Function to stop the application
stop_app() {
    print_status "Stopping FastAPI application..."
    docker-compose down
}

# Function to restart the application
restart_app() {
    print_status "Restarting FastAPI application..."
    docker-compose down
    docker-compose up --build -d
}

# Function to view logs
view_logs() {
    print_status "Showing application logs..."
    docker-compose logs -f
}

# Function to run tests
run_tests() {
    print_status "Running tests..."
    if [ "$1" = "docker" ]; then
        docker-compose exec app pytest
    else
        pytest
    fi
}

# Function to run tests with coverage
run_tests_coverage() {
    print_status "Running tests with coverage..."
    if [ "$1" = "docker" ]; then
        docker-compose exec app pytest --cov=src
    else
        pytest --cov=src
    fi
}

# Function to create a new migration
create_migration() {
    if [ -z "$1" ]; then
        print_error "Please provide a migration name"
        echo "Usage: $0 create-migration <migration_name>"
        exit 1
    fi
    
    migration_name="$1"
    timestamp=$(date +%Y%m%d_%H%M%S)
    filename="resources/migrations/${timestamp}_${migration_name}.sql"
    
    print_status "Creating migration: $filename"
    
    cat > "$filename" << EOF
-- Migration: ${timestamp}_${migration_name}.sql

-- Up migration
-- Add your SQL here

-- Down migration
-- Add rollback SQL here
EOF
    
    print_status "Migration file created: $filename"
    print_warning "Don't forget to add your SQL statements!"
}

# Function to apply migrations manually
apply_migrations() {
    print_status "Applying migrations manually..."
    if [ "$1" = "docker" ]; then
        docker-compose exec app python -c "
from src.database import db_manager
db_manager.apply_migrations()
"
    else
        python -c "
from src.database import db_manager
db_manager.apply_migrations()
"
    fi
}

# Function to show help
show_help() {
    echo "FastAPI Development Helper Script"
    echo ""
    echo "Usage: $0 <command> [options]"
    echo ""
    echo "Commands:"
    echo "  start              Start the application"
    echo "  start-detached     Start the application in background"
    echo "  stop               Stop the application"
    echo "  restart            Restart the application"
    echo "  logs               View application logs"
    echo "  test               Run tests"
    echo "  test-coverage      Run tests with coverage"
    echo "  create-migration   Create a new migration file"
    echo "  apply-migrations   Apply migrations manually"
    echo "  help               Show this help message"
    echo ""
    echo "Options:"
    echo "  --docker           Use Docker for commands (e.g., test --docker)"
    echo ""
    echo "Examples:"
    echo "  $0 start"
    echo "  $0 test --docker"
    echo "  $0 create-migration add_user_roles"
}

# Main script logic
case "$1" in
    start)
        start_app
        ;;
    start-detached)
        start_app_detached
        ;;
    stop)
        stop_app
        ;;
    restart)
        restart_app
        ;;
    logs)
        view_logs
        ;;
    test)
        if [ "$2" = "--docker" ]; then
            run_tests docker
        else
            run_tests
        fi
        ;;
    test-coverage)
        if [ "$2" = "--docker" ]; then
            run_tests_coverage docker
        else
            run_tests_coverage
        fi
        ;;
    create-migration)
        create_migration "$2"
        ;;
    apply-migrations)
        if [ "$2" = "--docker" ]; then
            apply_migrations docker
        else
            apply_migrations
        fi
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac 