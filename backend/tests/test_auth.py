"""
Tests for authentication endpoints
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


@pytest.mark.auth
@pytest.mark.integration
class TestRegisterEndpoint:
    """Tests for user registration endpoint"""
    
    async def test_register_new_user_success(
        self,
        client: AsyncClient,
        test_user_data: dict
    ):
        """Test successful user registration"""
        response = await client.post(
            "/api/v1/auth/register",
            json=test_user_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["full_name"] == test_user_data["full_name"]
        assert data["role"] == "user"
        assert data["is_active"] is True
        assert "id" in data
        assert "created_at" in data
        assert "hashed_password" not in data
        assert "password" not in data
    
    async def test_register_duplicate_email(
        self,
        client: AsyncClient,
        test_user: User
    ):
        """Test registration with existing email fails"""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "somepassword123",
                "full_name": "Another User"
            }
        )
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()
    
    async def test_register_invalid_email(
        self,
        client: AsyncClient
    ):
        """Test registration with invalid email format"""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "not-an-email",
                "password": "password123",
                "full_name": "Test User"
            }
        )
        
        assert response.status_code == 422
    
    async def test_register_missing_password(
        self,
        client: AsyncClient
    ):
        """Test registration without password fails"""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "full_name": "Test User"
            }
        )
        
        assert response.status_code == 422
    
    async def test_register_without_full_name(
        self,
        client: AsyncClient
    ):
        """Test registration without full_name (optional field)"""
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "noname@example.com",
                "password": "password123"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "noname@example.com"
        assert data["full_name"] is None


@pytest.mark.auth
@pytest.mark.integration
class TestLoginEndpoint:
    """Tests for user login endpoint"""
    
    async def test_login_success(
        self,
        client: AsyncClient,
        test_user: User
    ):
        """Test successful login with valid credentials"""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": "testpassword123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0
    
    async def test_login_wrong_password(
        self,
        client: AsyncClient,
        test_user: User
    ):
        """Test login with incorrect password fails"""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()
    
    async def test_login_nonexistent_user(
        self,
        client: AsyncClient
    ):
        """Test login with non-existent email fails"""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "nonexistent@example.com",
                "password": "password123"
            }
        )
        
        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()
    
    async def test_login_inactive_user(
        self,
        client: AsyncClient,
        test_inactive_user: User
    ):
        """Test login with inactive user fails"""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": test_inactive_user.email,
                "password": "testpassword123"
            }
        )
        
        assert response.status_code == 401
    
    async def test_login_missing_credentials(
        self,
        client: AsyncClient
    ):
        """Test login without credentials fails"""
        response = await client.post(
            "/api/v1/auth/login",
            data={}
        )
        
        assert response.status_code == 422
    
    async def test_login_empty_password(
        self,
        client: AsyncClient,
        test_user: User
    ):
        """Test login with empty password fails"""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": ""
            }
        )
        
        assert response.status_code == 422


@pytest.mark.auth
@pytest.mark.integration
class TestGetCurrentUserEndpoint:
    """Tests for get current user endpoint"""
    
    async def test_get_current_user_success(
        self,
        authenticated_client: AsyncClient,
        test_user: User
    ):
        """Test getting current user info with valid token"""
        response = await authenticated_client.get("/api/v1/auth/me")
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["full_name"] == test_user.full_name
        assert data["role"] == test_user.role
        assert data["is_active"] is True
        assert "id" in data
        assert "hashed_password" not in data
    
    async def test_get_current_user_no_token(
        self,
        client: AsyncClient
    ):
        """Test getting current user without token fails"""
        response = await client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
    
    async def test_get_current_user_invalid_token(
        self,
        client: AsyncClient
    ):
        """Test getting current user with invalid token fails"""
        client.headers["Authorization"] = "Bearer invalid_token_here"
        response = await client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
    
    async def test_get_current_user_malformed_token(
        self,
        client: AsyncClient
    ):
        """Test getting current user with malformed token fails"""
        client.headers["Authorization"] = "NotBearer token"
        response = await client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
    
    async def test_get_current_user_expired_token(
        self,
        client: AsyncClient,
        test_user: User
    ):
        """Test getting current user with expired token fails"""
        from datetime import timedelta
        from app.core.security import create_access_token
        
        # Create an expired token (negative expiry)
        expired_token = create_access_token(
            data={"sub": test_user.email},
            expires_delta=timedelta(minutes=-30)
        )
        
        client.headers["Authorization"] = f"Bearer {expired_token}"
        response = await client.get("/api/v1/auth/me")
        
        assert response.status_code == 401


@pytest.mark.auth
@pytest.mark.integration
class TestAuthenticationFlow:
    """Integration tests for complete authentication flow"""
    
    async def test_complete_auth_flow(
        self,
        client: AsyncClient,
        test_user_data: dict
    ):
        """Test complete flow: register -> login -> access protected endpoint"""
        # Step 1: Register
        register_response = await client.post(
            "/api/v1/auth/register",
            json=test_user_data
        )
        assert register_response.status_code == 201
        
        # Step 2: Login
        login_response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user_data["email"],
                "password": test_user_data["password"]
            }
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        
        # Step 3: Access protected endpoint
        client.headers["Authorization"] = f"Bearer {token}"
        me_response = await client.get("/api/v1/auth/me")
        assert me_response.status_code == 200
        assert me_response.json()["email"] == test_user_data["email"]
    
    async def test_token_reuse(
        self,
        authenticated_client: AsyncClient,
        test_user: User
    ):
        """Test that token can be reused for multiple requests"""
        # First request
        response1 = await authenticated_client.get("/api/v1/auth/me")
        assert response1.status_code == 200
        
        # Second request with same token
        response2 = await authenticated_client.get("/api/v1/auth/me")
        assert response2.status_code == 200
        
        # Both should return same user
        assert response1.json()["email"] == response2.json()["email"]