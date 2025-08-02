import pytest
from fastapi.testclient import TestClient


def test_create_user(client: TestClient):
    """Test creating a new user"""
    user_data = {
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "testpassword123",
        "is_active": True
    }
    
    response = client.post("/api/v1/users", json=user_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["full_name"] == user_data["full_name"]
    assert data["is_active"] == user_data["is_active"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_get_users(client: TestClient):
    """Test getting all users"""
    response = client.get("/api/v1/users")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)


def test_get_user(client: TestClient):
    """Test getting a specific user"""
    # First create a user
    user_data = {
        "email": "gettest@example.com",
        "full_name": "Get Test User",
        "password": "testpassword123"
    }
    
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    # Then get the user
    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == user_id
    assert data["email"] == user_data["email"]


def test_get_user_not_found(client: TestClient):
    """Test getting a non-existent user"""
    response = client.get("/api/v1/users/99999")
    assert response.status_code == 404


def test_update_user(client: TestClient):
    """Test updating a user"""
    # First create a user
    user_data = {
        "email": "updatetest@example.com",
        "full_name": "Update Test User",
        "password": "testpassword123"
    }
    
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    # Then update the user
    update_data = {
        "full_name": "Updated Name",
        "is_active": False
    }
    
    response = client.put(f"/api/v1/users/{user_id}", json=update_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["full_name"] == update_data["full_name"]
    assert data["is_active"] == update_data["is_active"]


def test_delete_user(client: TestClient):
    """Test deleting a user"""
    # First create a user
    user_data = {
        "email": "deletetest@example.com",
        "full_name": "Delete Test User",
        "password": "testpassword123"
    }
    
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    # Then delete the user
    response = client.delete(f"/api/v1/users/{user_id}")
    assert response.status_code == 204
    
    # Verify user is deleted
    get_response = client.get(f"/api/v1/users/{user_id}")
    assert get_response.status_code == 404 