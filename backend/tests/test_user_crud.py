"""
Tests for user CRUD operations
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.user import (
    get_user_by_email,
    get_user_by_id,
    create_user,
    authenticate_user
)
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import verify_password


@pytest.mark.crud
@pytest.mark.unit
class TestGetUserByEmail:
    """Tests for get_user_by_email function"""
    
    async def test_get_existing_user_by_email(
        self,
        test_db_session: AsyncSession,
        test_user: User
    ):
        """Test retrieving an existing user by email"""
        user = await get_user_by_email(test_db_session, test_user.email)
        
        assert user is not None
        assert user.email == test_user.email
        assert user.id == test_user.id
        assert user.full_name == test_user.full_name
    
    async def test_get_nonexistent_user_by_email(
        self,
        test_db_session: AsyncSession
    ):
        """Test retrieving non-existent user returns None"""
        user = await get_user_by_email(test_db_session, "nonexistent@example.com")
        
        assert user is None
    
    async def test_get_user_by_email_case_sensitive(
        self,
        test_db_session: AsyncSession,
        test_user: User
    ):
        """Test email lookup is case-sensitive"""
        # Try with different case
        user = await get_user_by_email(
            test_db_session,
            test_user.email.upper()
        )
        
        # Should not find user (case-sensitive)
        assert user is None
    
    async def test_get_user_by_empty_email(
        self,
        test_db_session: AsyncSession
    ):
        """Test retrieving user with empty email returns None"""
        user = await get_user_by_email(test_db_session, "")
        
        assert user is None


@pytest.mark.crud
@pytest.mark.unit
class TestGetUserById:
    """Tests for get_user_by_id function"""
    
    async def test_get_existing_user_by_id(
        self,
        test_db_session: AsyncSession,
        test_user: User
    ):
        """Test retrieving an existing user by ID"""
        user = await get_user_by_id(test_db_session, str(test_user.id))
        
        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email
    
    async def test_get_nonexistent_user_by_id(
        self,
        test_db_session: AsyncSession
    ):
        """Test retrieving non-existent user by ID returns None"""
        import uuid
        fake_id = str(uuid.uuid4())
        user = await get_user_by_id(test_db_session, fake_id)
        
        assert user is None
    
    async def test_get_user_by_invalid_id_format(
        self,
        test_db_session: AsyncSession
    ):
        """Test retrieving user with invalid ID format"""
        # This should handle gracefully or raise appropriate error
        user = await get_user_by_id(test_db_session, "not-a-valid-uuid")
        
        assert user is None


@pytest.mark.crud
@pytest.mark.unit
class TestCreateUser:
    """Tests for create_user function"""
    
    async def test_create_user_success(
        self,
        test_db_session: AsyncSession
    ):
        """Test creating a new user successfully"""
        user_data = UserCreate(
            email="newuser@example.com",
            password="newpassword123",
            full_name="New User"
        )
        
        user = await create_user(test_db_session, user_data)
        
        assert user is not None
        assert user.email == user_data.email
        assert user.full_name == user_data.full_name
        assert user.role == "user"
        assert user.is_active is True
        assert user.id is not None
        assert user.created_at is not None
        assert user.updated_at is not None
    
    async def test_create_user_password_hashed(
        self,
        test_db_session: AsyncSession
    ):
        """Test that user password is properly hashed"""
        plain_password = "plainpassword123"
        user_data = UserCreate(
            email="hashtest@example.com",
            password=plain_password,
            full_name="Hash Test"
        )
        
        user = await create_user(test_db_session, user_data)
        
        # Password should be hashed, not stored as plain text
        assert user.hashed_password != plain_password
        assert user.hashed_password.startswith("$2b$")
        # Verify the hash works
        assert verify_password(plain_password, user.hashed_password)
    
    async def test_create_user_without_full_name(
        self,
        test_db_session: AsyncSession
    ):
        """Test creating user without full_name (optional field)"""
        user_data = UserCreate(
            email="noname@example.com",
            password="password123"
        )
        
        user = await create_user(test_db_session, user_data)
        
        assert user is not None
        assert user.email == user_data.email
        assert user.full_name is None
    
    async def test_create_user_default_role(
        self,
        test_db_session: AsyncSession
    ):
        """Test that new users get default 'user' role"""
        user_data = UserCreate(
            email="defaultrole@example.com",
            password="password123",
            full_name="Default Role User"
        )
        
        user = await create_user(test_db_session, user_data)
        
        assert user.role == "user"
    
    async def test_create_user_default_active_status(
        self,
        test_db_session: AsyncSession
    ):
        """Test that new users are active by default"""
        user_data = UserCreate(
            email="activeuser@example.com",
            password="password123",
            full_name="Active User"
        )
        
        user = await create_user(test_db_session, user_data)
        
        assert user.is_active is True
    
    async def test_create_multiple_users(
        self,
        test_db_session: AsyncSession
    ):
        """Test creating multiple users"""
        user1_data = UserCreate(
            email="user1@example.com",
            password="password123",
            full_name="User One"
        )
        user2_data = UserCreate(
            email="user2@example.com",
            password="password456",
            full_name="User Two"
        )
        
        user1 = await create_user(test_db_session, user1_data)
        user2 = await create_user(test_db_session, user2_data)
        
        assert user1.id != user2.id
        assert user1.email != user2.email
        assert user1.hashed_password != user2.hashed_password


@pytest.mark.crud
@pytest.mark.unit
class TestAuthenticateUser:
    """Tests for authenticate_user function"""
    
    async def test_authenticate_valid_credentials(
        self,
        test_db_session: AsyncSession,
        test_user: User
    ):
        """Test authentication with valid credentials"""
        user = await authenticate_user(
            test_db_session,
            email=test_user.email,
            password="testpassword123"
        )
        
        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email
    
    async def test_authenticate_wrong_password(
        self,
        test_db_session: AsyncSession,
        test_user: User
    ):
        """Test authentication with wrong password returns None"""
        user = await authenticate_user(
            test_db_session,
            email=test_user.email,
            password="wrongpassword"
        )
        
        assert user is None
    
    async def test_authenticate_nonexistent_email(
        self,
        test_db_session: AsyncSession
    ):
        """Test authentication with non-existent email returns None"""
        user = await authenticate_user(
            test_db_session,
            email="nonexistent@example.com",
            password="password123"
        )
        
        assert user is None
    
    async def test_authenticate_inactive_user(
        self,
        test_db_session: AsyncSession,
        test_inactive_user: User
    ):
        """Test authentication with inactive user returns None"""
        user = await authenticate_user(
            test_db_session,
            email=test_inactive_user.email,
            password="testpassword123"
        )
        
        assert user is None
    
    async def test_authenticate_empty_password(
        self,
        test_db_session: AsyncSession,
        test_user: User
    ):
        """Test authentication with empty password returns None"""
        user = await authenticate_user(
            test_db_session,
            email=test_user.email,
            password=""
        )
        
        assert user is None
    
    async def test_authenticate_empty_email(
        self,
        test_db_session: AsyncSession
    ):
        """Test authentication with empty email returns None"""
        user = await authenticate_user(
            test_db_session,
            email="",
            password="password123"
        )
        
        assert user is None
    
    async def test_authenticate_case_sensitive_password(
        self,
        test_db_session: AsyncSession,
        test_user: User
    ):
        """Test that password authentication is case-sensitive"""
        # Try with different case
        user = await authenticate_user(
            test_db_session,
            email=test_user.email,
            password="TESTPASSWORD123"
        )
        
        assert user is None


@pytest.mark.crud
@pytest.mark.integration
class TestUserCRUDIntegration:
    """Integration tests for user CRUD operations"""
    
    async def test_create_and_retrieve_user(
        self,
        test_db_session: AsyncSession
    ):
        """Test creating a user and retrieving it"""
        # Create user
        user_data = UserCreate(
            email="integration@example.com",
            password="password123",
            full_name="Integration Test"
        )
        created_user = await create_user(test_db_session, user_data)
        
        # Retrieve by email
        retrieved_by_email = await get_user_by_email(
            test_db_session,
            user_data.email
        )
        assert retrieved_by_email is not None
        assert retrieved_by_email.id == created_user.id
        
        # Retrieve by ID
        retrieved_by_id = await get_user_by_id(
            test_db_session,
            str(created_user.id)
        )
        assert retrieved_by_id is not None
        assert retrieved_by_id.email == created_user.email
    
    async def test_create_and_authenticate_user(
        self,
        test_db_session: AsyncSession
    ):
        """Test creating a user and authenticating"""
        password = "mypassword123"
        user_data = UserCreate(
            email="authtest@example.com",
            password=password,
            full_name="Auth Test"
        )
        
        # Create user
        created_user = await create_user(test_db_session, user_data)
        
        # Authenticate with correct credentials
        authenticated_user = await authenticate_user(
            test_db_session,
            email=created_user.email,
            password=password
        )
        
        assert authenticated_user is not None
        assert authenticated_user.id == created_user.id
        assert authenticated_user.email == created_user.email
    
    async def test_multiple_users_independent(
        self,
        test_db_session: AsyncSession
    ):
        """Test that multiple users are independent"""
        # Create first user
        user1_data = UserCreate(
            email="user1@test.com",
            password="password1",
            full_name="User One"
        )
        user1 = await create_user(test_db_session, user1_data)
        
        # Create second user
        user2_data = UserCreate(
            email="user2@test.com",
            password="password2",
            full_name="User Two"
        )
        user2 = await create_user(test_db_session, user2_data)
        
        # Authenticate user1
        auth1 = await authenticate_user(
            test_db_session,
            email=user1.email,
            password="password1"
        )
        assert auth1 is not None
        assert auth1.id == user1.id
        
        # Authenticate user2
        auth2 = await authenticate_user(
            test_db_session,
            email=user2.email,
            password="password2"
        )
        assert auth2 is not None
        assert auth2.id == user2.id
        
        # Cross-authentication should fail
        cross_auth = await authenticate_user(
            test_db_session,
            email=user1.email,
            password="password2"
        )
        assert cross_auth is None