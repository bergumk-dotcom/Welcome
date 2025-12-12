"""
Tests for security utilities (password hashing and JWT tokens)
"""

import pytest
from datetime import timedelta, datetime

from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token
)


@pytest.mark.security
@pytest.mark.unit
class TestPasswordHashing:
    """Tests for password hashing functions"""
    
    def test_hash_password(self):
        """Test password hashing generates a hash"""
        password = "mysecretpassword123"
        hashed = get_password_hash(password)
        
        assert hashed is not None
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt hash prefix
    
    def test_hash_different_passwords_produce_different_hashes(self):
        """Test that different passwords produce different hashes"""
        password1 = "password123"
        password2 = "password456"
        
        hash1 = get_password_hash(password1)
        hash2 = get_password_hash(password2)
        
        assert hash1 != hash2
    
    def test_same_password_produces_different_hashes(self):
        """Test that hashing the same password twice produces different hashes (salt)"""
        password = "samepassword123"
        
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        # Due to salt, same password should produce different hashes
        assert hash1 != hash2
    
    def test_verify_correct_password(self):
        """Test verifying correct password returns True"""
        password = "correctpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_incorrect_password(self):
        """Test verifying incorrect password returns False"""
        password = "correctpassword123"
        wrong_password = "wrongpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_verify_empty_password(self):
        """Test verifying empty password returns False"""
        password = "password123"
        hashed = get_password_hash(password)
        
        assert verify_password("", hashed) is False
    
    def test_hash_empty_password(self):
        """Test hashing empty password still produces a hash"""
        hashed = get_password_hash("")
        
        assert hashed is not None
        assert len(hashed) > 0
    
    def test_verify_password_case_sensitive(self):
        """Test password verification is case-sensitive"""
        password = "Password123"
        hashed = get_password_hash(password)
        
        assert verify_password("password123", hashed) is False
        assert verify_password("PASSWORD123", hashed) is False
        assert verify_password("Password123", hashed) is True
    
    def test_hash_special_characters(self):
        """Test hashing passwords with special characters"""
        password = "p@ssw0rd!#$%^&*()"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_hash_unicode_characters(self):
        """Test hashing passwords with unicode characters"""
        password = "пароль123密码"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True


@pytest.mark.security
@pytest.mark.unit
class TestJWTTokens:
    """Tests for JWT token creation and decoding"""
    
    def test_create_access_token(self):
        """Test creating a JWT access token"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
        # JWT tokens have 3 parts separated by dots
        assert token.count(".") == 2
    
    def test_create_token_with_expiry(self):
        """Test creating token with custom expiry"""
        data = {"sub": "test@example.com"}
        expires_delta = timedelta(minutes=15)
        token = create_access_token(data, expires_delta)
        
        assert token is not None
        assert isinstance(token, str)
    
    def test_decode_valid_token(self):
        """Test decoding a valid token"""
        email = "test@example.com"
        data = {"sub": email}
        token = create_access_token(data)
        
        decoded = decode_access_token(token)
        
        assert decoded is not None
        assert decoded["sub"] == email
        assert "exp" in decoded
    
    def test_decode_invalid_token(self):
        """Test decoding an invalid token returns None"""
        invalid_token = "invalid.token.here"
        
        decoded = decode_access_token(invalid_token)
        
        assert decoded is None
    
    def test_decode_malformed_token(self):
        """Test decoding a malformed token returns None"""
        malformed_token = "not-a-jwt-token"
        
        decoded = decode_access_token(malformed_token)
        
        assert decoded is None
    
    def test_decode_empty_token(self):
        """Test decoding an empty token returns None"""
        decoded = decode_access_token("")
        
        assert decoded is None
    
    def test_token_contains_expiry(self):
        """Test that created token contains expiry claim"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        decoded = decode_access_token(token)
        
        assert "exp" in decoded
        assert isinstance(decoded["exp"], int)
        # Expiry should be in the future
        assert decoded["exp"] > datetime.utcnow().timestamp()
    
    def test_token_with_additional_claims(self):
        """Test creating token with additional claims"""
        data = {
            "sub": "test@example.com",
            "role": "admin",
            "permissions": ["read", "write"]
        }
        token = create_access_token(data)
        decoded = decode_access_token(token)
        
        assert decoded["sub"] == "test@example.com"
        assert decoded["role"] == "admin"
        assert decoded["permissions"] == ["read", "write"]
    
    def test_expired_token_decode(self):
        """Test that expired token cannot be decoded"""
        data = {"sub": "test@example.com"}
        # Create token that expires immediately
        expires_delta = timedelta(seconds=-1)
        token = create_access_token(data, expires_delta)
        
        decoded = decode_access_token(token)
        
        # Expired token should return None
        assert decoded is None
    
    def test_token_different_for_same_data(self):
        """Test that creating tokens with same data produces different tokens"""
        data = {"sub": "test@example.com"}
        
        token1 = create_access_token(data)
        token2 = create_access_token(data)
        
        # Tokens should be different due to different expiry times
        assert token1 != token2
    
    def test_token_with_no_subject(self):
        """Test creating token without 'sub' claim"""
        data = {"user_id": "123"}
        token = create_access_token(data)
        decoded = decode_access_token(token)
        
        assert decoded is not None
        assert "user_id" in decoded
        assert "sub" not in decoded


@pytest.mark.security
@pytest.mark.integration
class TestSecurityIntegration:
    """Integration tests for security functions"""
    
    def test_password_hash_and_verify_workflow(self):
        """Test complete password hash and verify workflow"""
        original_password = "userpassword123"
        
        # Hash the password
        hashed = get_password_hash(original_password)
        
        # Verify correct password
        assert verify_password(original_password, hashed) is True
        
        # Verify incorrect password
        assert verify_password("wrongpassword", hashed) is False
    
    def test_token_create_and_decode_workflow(self):
        """Test complete token creation and decoding workflow"""
        user_email = "user@example.com"
        user_role = "admin"
        
        # Create token
        token = create_access_token(
            data={"sub": user_email, "role": user_role},
            expires_delta=timedelta(minutes=30)
        )
        
        # Decode token
        decoded = decode_access_token(token)
        
        # Verify data
        assert decoded is not None
        assert decoded["sub"] == user_email
        assert decoded["role"] == user_role
    
    def test_multiple_users_different_tokens(self):
        """Test that different users get different tokens"""
        user1_data = {"sub": "user1@example.com"}
        user2_data = {"sub": "user2@example.com"}
        
        token1 = create_access_token(user1_data)
        token2 = create_access_token(user2_data)
        
        assert token1 != token2
        
        decoded1 = decode_access_token(token1)
        decoded2 = decode_access_token(token2)
        
        assert decoded1["sub"] == "user1@example.com"
        assert decoded2["sub"] == "user2@example.com"