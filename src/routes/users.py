from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
from src.models import User, UserCreate, UserUpdate
from src.database import db_manager

router = APIRouter()


@router.get("/users", response_model=List[User])
async def get_users():
    """Get all users"""
    try:
        with db_manager.get_cursor() as cursor:
            cursor.execute("""
                SELECT id, email, full_name, is_active, created_at, updated_at
                FROM users
                ORDER BY created_at DESC
            """)
            users = cursor.fetchall()
            return [User(**user) for user in users]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    """Get a specific user by ID"""
    try:
        with db_manager.get_cursor() as cursor:
            cursor.execute("""
                SELECT id, email, full_name, is_active, created_at, updated_at
                FROM users
                WHERE id = %s
            """, (user_id,))
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            return User(**user)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.post("/users", response_model=User, status_code=201)
async def create_user(user: UserCreate):
    """Create a new user"""
    try:
        with db_manager.get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO users (email, full_name, password_hash, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, email, full_name, is_active, created_at, updated_at
            """, (
                user.email,
                user.full_name,
                user.password,  # In production, hash the password
                user.is_active,
                datetime.utcnow(),
                datetime.utcnow()
            ))
            new_user = cursor.fetchone()
            return User(**new_user)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.put("/users/{user_id}", response_model=User)
async def update_user(user_id: int, user_update: UserUpdate):
    """Update a user"""
    try:
        with db_manager.get_cursor() as cursor:
            # Build dynamic update query
            update_fields = []
            values = []
            
            if user_update.email is not None:
                update_fields.append("email = %s")
                values.append(user_update.email)
            
            if user_update.full_name is not None:
                update_fields.append("full_name = %s")
                values.append(user_update.full_name)
            
            if user_update.is_active is not None:
                update_fields.append("is_active = %s")
                values.append(user_update.is_active)
            
            if not update_fields:
                raise HTTPException(status_code=400, detail="No fields to update")
            
            update_fields.append("updated_at = %s")
            values.append(datetime.utcnow())
            values.append(user_id)
            
            query = f"""
                UPDATE users 
                SET {', '.join(update_fields)}
                WHERE id = %s
                RETURNING id, email, full_name, is_active, created_at, updated_at
            """
            
            cursor.execute(query, values)
            updated_user = cursor.fetchone()
            
            if not updated_user:
                raise HTTPException(status_code=404, detail="User not found")
            
            return User(**updated_user)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int):
    """Delete a user"""
    try:
        with db_manager.get_cursor() as cursor:
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}") 