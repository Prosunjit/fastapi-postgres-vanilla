import os
import time
from contextlib import contextmanager
from typing import Generator
import psycopg2
from psycopg2.extras import RealDictCursor
from yoyo import read_migrations
from yoyo import get_backend
from src.config import settings


class DatabaseManager:
    """Database manager for handling connections and migrations"""
    
    def __init__(self):
        self.database_url = settings.database_url
        self.migrations_path = "resources/migrations"
    
    def get_connection(self):
        """Get a database connection"""
        return psycopg2.connect(self.database_url)
    
    @contextmanager
    def get_cursor(self) -> Generator:
        """Context manager for database cursor"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            yield cursor
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()
    
    def wait_for_database(self, max_retries: int = 30, delay: int = 2):
        """Wait for database to be ready"""
        for attempt in range(max_retries):
            try:
                with self.get_connection() as conn:
                    with conn.cursor() as cursor:
                        cursor.execute("SELECT 1")
                print("Database is ready!")
                return
            except Exception as e:
                print(f"Database not ready (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(delay)
                else:
                    raise Exception("Database connection failed after maximum retries")
    
    def apply_migrations(self):
        """Apply Yoyo migrations"""
        try:
            # Create migrations directory if it doesn't exist
            os.makedirs(self.migrations_path, exist_ok=True)
            
            # Get the backend
            backend = get_backend(self.database_url)
            
            # Read migrations
            migrations = read_migrations(self.migrations_path)
            
            if not migrations:
                print("No migrations found")
                return
            
            # Apply migrations
            with backend.lock():
                # Get migrations that need to be applied
                to_apply = backend.to_apply(migrations)
                if to_apply:
                    print(f"Applying {len(to_apply)} migrations...")
                    for migration in to_apply:
                        print(f"  - Applying: {migration.id}")
                        try:
                            backend.apply_one(migration)
                            print(f"    ✅ Successfully applied: {migration.id}")
                        except Exception as e:
                            print(f"    ❌ Error applying {migration.id}: {e}")
                            raise
                    print(f"Applied {len(to_apply)} migrations successfully")
                else:
                    print("All migrations are already applied")
                
        except Exception as e:
            print(f"Error applying migrations: {e}")
            raise


# Global database manager instance
db_manager = DatabaseManager() 