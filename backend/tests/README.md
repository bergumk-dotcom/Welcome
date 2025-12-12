# Backend Testing Documentation

This directory contains the comprehensive test suite for the SnapDev backend API, focusing on Phase One authentication functionality.

## Table of Contents

- [Overview](#overview)
- [Test Structure](#test-structure)
- [Running Tests](#running-tests)
- [Test Coverage](#test-coverage)
- [Writing Tests](#writing-tests)
- [Test Fixtures](#test-fixtures)
- [Best Practices](#best-practices)

## Overview

The test suite uses:
- **pytest**: Testing framework with async support
- **pytest-asyncio**: Async test support
- **pytest-cov**: Code coverage reporting
- **httpx**: Async HTTP client for API testing
- **SQLite**: In-memory database for isolated testing

## Test Structure

```
tests/
├── __init__.py              # Test package initialization
├── conftest.py              # Shared fixtures and configuration
├── test_auth.py             # Authentication endpoint tests
├── test_security.py         # Security utility tests (hashing, JWT)
├── test_user_crud.py        # User CRUD operation tests
└── README.md                # This file
```

### Test Files

#### `test_auth.py`
Tests for authentication endpoints:
- User registration (`POST /api/v1/auth/register`)
- User login (`POST /api/v1/auth/login`)
- Get current user (`GET /api/v1/auth/me`)
- Complete authentication flows

**Test Classes:**
- `TestRegisterEndpoint`: Registration functionality
- `TestLoginEndpoint`: Login functionality
- `TestGetCurrentUserEndpoint`: Protected endpoint access
- `TestAuthenticationFlow`: End-to-end authentication workflows

#### `test_security.py`
Tests for security utilities:
- Password hashing and verification
- JWT token creation and decoding
- Token expiration handling
- Security edge cases

**Test Classes:**
- `TestPasswordHashing`: Password hashing functions
- `TestJWTTokens`: JWT token operations
- `TestSecurityIntegration`: Integration scenarios

#### `test_user_crud.py`
Tests for user CRUD operations:
- Creating users
- Retrieving users by email and ID
- User authentication
- Database operations

**Test Classes:**
- `TestGetUserByEmail`: Email-based user retrieval
- `TestGetUserById`: ID-based user retrieval
- `TestCreateUser`: User creation
- `TestAuthenticateUser`: User authentication
- `TestUserCRUDIntegration`: Integration scenarios

## Running Tests

### Run All Tests

```bash
# From the backend directory
pytest

# With verbose output
pytest -v

# With output capture disabled (see print statements)
pytest -s
```

### Run Specific Test Files

```bash
# Run only authentication tests
pytest tests/test_auth.py

# Run only security tests
pytest tests/test_security.py

# Run only CRUD tests
pytest tests/test_user_crud.py
```

### Run Specific Test Classes or Functions

```bash
# Run a specific test class
pytest tests/test_auth.py::TestRegisterEndpoint

# Run a specific test function
pytest tests/test_auth.py::TestRegisterEndpoint::test_register_new_user_success
```

### Run Tests by Marker

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run only authentication tests
pytest -m auth

# Run only security tests
pytest -m security

# Run only CRUD tests
pytest -m crud
```

### Run Tests with Coverage

```bash
# Run with coverage report
pytest --cov=app --cov-report=term-missing

# Generate HTML coverage report
pytest --cov=app --cov-report=html

# View HTML report (opens in browser)
open htmlcov/index.html
```

## Test Coverage

### Current Coverage Goals

- **Authentication Endpoints**: 100% coverage
- **Security Utilities**: 100% coverage
- **User CRUD Operations**: 100% coverage

### Viewing Coverage Reports

After running tests with coverage:

```bash
# Terminal report (shows missing lines)
pytest --cov=app --cov-report=term-missing

# HTML report (detailed, interactive)
pytest --cov=app --cov-report=html
open htmlcov/index.html

# XML report (for CI/CD)
pytest --cov=app --cov-report=xml
```

### Coverage Configuration

Coverage settings are configured in [`pytest.ini`](../pytest.ini):
- Source directory: `app/`
- Excluded: tests, migrations, cache, virtual environments
- Branch coverage enabled
- Minimum precision: 2 decimal places

## Writing Tests

### Test Naming Conventions

- Test files: `test_*.py`
- Test classes: `Test*`
- Test functions: `test_*`
- Use descriptive names that explain what is being tested

### Example Test Structure

```python
import pytest
from httpx import AsyncClient

@pytest.mark.auth
@pytest.mark.integration
class TestMyFeature:
    """Tests for my feature"""
    
    async def test_feature_success(self, client: AsyncClient):
        """Test successful feature execution"""
        response = await client.post("/api/v1/endpoint", json={...})
        
        assert response.status_code == 200
        assert response.json()["key"] == "expected_value"
    
    async def test_feature_failure(self, client: AsyncClient):
        """Test feature failure handling"""
        response = await client.post("/api/v1/endpoint", json={...})
        
        assert response.status_code == 400
        assert "error" in response.json()["detail"]
```

### Test Markers

Use markers to categorize tests:

```python
@pytest.mark.unit          # Unit tests (isolated, fast)
@pytest.mark.integration   # Integration tests (multiple components)
@pytest.mark.auth          # Authentication-related tests
@pytest.mark.security      # Security-related tests
@pytest.mark.crud          # CRUD operation tests
@pytest.mark.slow          # Slow-running tests
```

## Test Fixtures

Fixtures are defined in [`conftest.py`](conftest.py) and provide reusable test components.

### Available Fixtures

#### Database Fixtures

- **`test_db_engine`**: Test database engine (SQLite in-memory)
- **`test_db_session`**: Test database session (function-scoped)

```python
async def test_with_db(test_db_session: AsyncSession):
    # Use test_db_session for database operations
    pass
```

#### Client Fixtures

- **`client`**: Async HTTP client for API testing
- **`authenticated_client`**: Pre-authenticated client with valid token

```python
async def test_with_client(client: AsyncClient):
    response = await client.get("/api/v1/endpoint")
    assert response.status_code == 200

async def test_with_auth(authenticated_client: AsyncClient):
    # Client already has valid Authorization header
    response = await authenticated_client.get("/api/v1/auth/me")
    assert response.status_code == 200
```

#### User Fixtures

- **`test_user`**: Active test user (email: test@example.com)
- **`test_inactive_user`**: Inactive test user
- **`test_admin_user`**: Admin test user

```python
async def test_with_user(test_user: User):
    assert test_user.email == "test@example.com"
    assert test_user.is_active is True
```

#### Data Fixtures

- **`test_user_data`**: Sample user registration data
- **`test_user_credentials`**: Sample login credentials

```python
def test_with_data(test_user_data: dict):
    assert "email" in test_user_data
    assert "password" in test_user_data
```

### Creating Custom Fixtures

Add new fixtures to `conftest.py`:

```python
@pytest_asyncio.fixture
async def my_custom_fixture(test_db_session: AsyncSession):
    # Setup
    data = await create_test_data(test_db_session)
    
    yield data
    
    # Teardown (if needed)
    await cleanup_test_data(test_db_session)
```

## Best Practices

### 1. Test Isolation

- Each test should be independent
- Use fixtures for setup and teardown
- Don't rely on test execution order
- Clean up after tests (fixtures handle this automatically)

### 2. Test Organization

- Group related tests in classes
- Use descriptive test names
- One assertion concept per test
- Test both success and failure cases

### 3. Async Testing

- Use `async def` for async tests
- Use `await` for async operations
- Use `@pytest_asyncio.fixture` for async fixtures

```python
async def test_async_operation(client: AsyncClient):
    response = await client.get("/api/v1/endpoint")
    assert response.status_code == 200
```

### 4. Assertions

- Use clear, specific assertions
- Test one thing per test
- Include helpful assertion messages when needed

```python
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
assert "email" in data, "Response missing email field"
```

### 5. Test Data

- Use fixtures for reusable test data
- Keep test data simple and focused
- Don't use production data in tests

### 6. Coverage

- Aim for high coverage (>90%)
- Test edge cases and error conditions
- Don't just test happy paths
- Coverage is a guide, not a goal

### 7. Performance

- Keep tests fast
- Use in-memory database for speed
- Mark slow tests with `@pytest.mark.slow`
- Run slow tests separately in CI/CD

### 8. Documentation

- Add docstrings to test classes and functions
- Explain what is being tested and why
- Document any complex test setup

## Continuous Integration

### Running Tests in CI/CD

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests with coverage
pytest --cov=app --cov-report=xml --cov-report=term

# Check coverage threshold (optional)
pytest --cov=app --cov-fail-under=90
```

### GitHub Actions Example

```yaml
- name: Run tests
  run: |
    pytest --cov=app --cov-report=xml
    
- name: Upload coverage
  uses: codecov/codecov-action@v3
  with:
    file: ./coverage.xml
```

## Troubleshooting

### Common Issues

#### Import Errors

```bash
# Make sure you're in the backend directory
cd backend

# Install dependencies
pip install -r requirements.txt
```

#### Database Errors

Tests use SQLite in-memory database, so no external database is needed. If you see database errors:

```bash
# Check that SQLAlchemy and aiosqlite are installed
pip install sqlalchemy[asyncio] aiosqlite
```

#### Async Errors

```bash
# Make sure pytest-asyncio is installed
pip install pytest-asyncio

# Check pytest.ini has asyncio_mode = auto
```

#### Fixture Not Found

Make sure fixtures are defined in `conftest.py` or imported properly.

## Additional Resources

- [pytest Documentation](https://docs.pytest.org/)
- [pytest-asyncio Documentation](https://pytest-asyncio.readthedocs.io/)
- [httpx Documentation](https://www.python-httpx.org/)
- [FastAPI Testing Guide](https://fastapi.tiangolo.com/tutorial/testing/)

## Contributing

When adding new features:

1. Write tests first (TDD approach recommended)
2. Ensure all tests pass
3. Maintain or improve coverage
4. Follow existing test patterns
5. Update this documentation if needed

## Questions?

For questions about testing, please refer to:
- This documentation
- Existing test examples
- FastAPI testing documentation
- pytest documentation