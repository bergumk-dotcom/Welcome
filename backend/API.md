# API Documentation - Phase One

Complete API reference for SnapDev Backend Phase One (Authentication).

## Base URL

```
http://localhost:8000
```

## API Version

```
/api/v1
```

All endpoints are prefixed with `/api/v1` unless otherwise noted.

## Authentication

Phase One implements JWT (JSON Web Token) based authentication.

### Authentication Flow

1. **Register** a new user account
2. **Login** to receive an access token
3. **Use the token** in the `Authorization` header for protected endpoints

### Token Format

```
Authorization: Bearer <access_token>
```

### Token Expiration

- Default: 30 minutes (configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`)
- After expiration, users must login again to get a new token

---

## Endpoints

### Root Endpoints

#### GET /

Get API information.

**Authentication:** Not required

**Response:**
```json
{
  "message": "SnapDev API",
  "version": "0.1.0",
  "docs": "/api/v1/docs"
}
```

**Example:**
```bash
curl http://localhost:8000/
```

---

#### GET /health

Health check endpoint.

**Authentication:** Not required

**Response:**
```json
{
  "status": "healthy"
}
```

**Example:**
```bash
curl http://localhost:8000/health
```

---

### Authentication Endpoints

#### POST /api/v1/auth/register

Register a new user account.

**Authentication:** Not required

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe"  // optional
}
```

**Validation Rules:**
- `email`: Must be a valid email address
- `password`: Minimum 8 characters
- `full_name`: Optional string

**Success Response (201 Created):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T12:00:00.000Z",
  "updated_at": "2024-01-01T12:00:00.000Z"
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Email already registered"
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123",
    "full_name": "John Doe"
  }'
```

**Python Example:**
```python
import httpx

async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8000/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "password": "securepassword123",
            "full_name": "John Doe"
        }
    )
    user = response.json()
    print(f"User created: {user['id']}")
```

---

#### POST /api/v1/auth/login

Login and receive an access token.

**Authentication:** Not required

**Request Body (Form Data):**
```
username=user@example.com
password=securepassword123
```

**Note:** Despite the field name being `username`, you should provide the user's email address. This follows the OAuth2 password flow specification.

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyQGV4YW1wbGUuY29tIiwiZXhwIjoxNjQwOTk1MjAwfQ.signature",
  "token_type": "bearer"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Incorrect email or password"
}
```

**Example (curl):**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=securepassword123"
```

**Example (httpx):**
```python
import httpx

async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8000/api/v1/auth/login",
        data={
            "username": "user@example.com",
            "password": "securepassword123"
        }
    )
    token_data = response.json()
    access_token = token_data["access_token"]
    print(f"Access token: {access_token}")
```

**Complete Login Flow Example:**
```bash
# 1. Login and save token
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=securepassword123" \
  | jq -r '.access_token')

# 2. Use token for authenticated requests
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN"
```

---

#### GET /api/v1/auth/me

Get current authenticated user information.

**Authentication:** Required (Bearer token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T12:00:00.000Z",
  "updated_at": "2024-01-01T12:00:00.000Z"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Could not validate credentials"
}
```

**Example:**
```bash
# Replace YOUR_TOKEN with actual token from login
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Python Example:**
```python
import httpx

async with httpx.AsyncClient() as client:
    # First, login to get token
    login_response = await client.post(
        "http://localhost:8000/api/v1/auth/login",
        data={
            "username": "user@example.com",
            "password": "securepassword123"
        }
    )
    token = login_response.json()["access_token"]
    
    # Then, get current user info
    headers = {"Authorization": f"Bearer {token}"}
    user_response = await client.get(
        "http://localhost:8000/api/v1/auth/me",
        headers=headers
    )
    user = user_response.json()
    print(f"Current user: {user['email']}")
```

---

## Data Models

### User

Represents a user account in the system.

**Fields:**

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `id` | UUID | Unique user identifier | Auto-generated |
| `email` | string | User's email address (unique) | Yes |
| `full_name` | string | User's full name | No |
| `role` | string | User role (default: "user") | Auto-set |
| `is_active` | boolean | Account active status | Auto-set (true) |
| `created_at` | datetime | Account creation timestamp | Auto-generated |
| `updated_at` | datetime | Last update timestamp | Auto-generated |

**Example:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T12:00:00.000Z",
  "updated_at": "2024-01-01T12:00:00.000Z"
}
```

---

### Token

JWT access token response.

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `access_token` | string | JWT access token |
| `token_type` | string | Token type (always "bearer") |

**Example:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Token Payload:**
```json
{
  "sub": "user@example.com",
  "exp": 1640995200
}
```

- `sub`: Subject (user's email)
- `exp`: Expiration timestamp (Unix timestamp)

---

## Error Responses

All error responses follow a consistent format.

### Error Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes

| Code | Meaning | When It Occurs |
|------|---------|----------------|
| 200 | OK | Request succeeded |
| 201 | Created | Resource created successfully |
| 400 | Bad Request | Invalid request data or validation error |
| 401 | Unauthorized | Missing or invalid authentication token |
| 404 | Not Found | Resource not found |
| 422 | Unprocessable Entity | Request validation failed |
| 500 | Internal Server Error | Server error |

### Example Error Responses

**Validation Error (422):**
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

**Authentication Error (401):**
```json
{
  "detail": "Could not validate credentials"
}
```

**Duplicate Email (400):**
```json
{
  "detail": "Email already registered"
}
```

---

## Complete Usage Examples

### Example 1: Register and Login Flow

```bash
#!/bin/bash

# 1. Register a new user
echo "Registering new user..."
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "securepass123",
    "full_name": "New User"
  }'

# 2. Login to get access token
echo -e "\n\nLogging in..."
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=newuser@example.com&password=securepass123" \
  | jq -r '.access_token')

echo "Access Token: $TOKEN"

# 3. Get current user info
echo -e "\n\nGetting user info..."
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN"
```

---

### Example 2: Python Client

```python
import asyncio
import httpx

class SnapDevClient:
    """Simple client for SnapDev API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.token = None
    
    async def register(self, email: str, password: str, full_name: str = None):
        """Register a new user"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/register",
                json={
                    "email": email,
                    "password": password,
                    "full_name": full_name
                }
            )
            response.raise_for_status()
            return response.json()
    
    async def login(self, email: str, password: str):
        """Login and store access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/login",
                data={
                    "username": email,
                    "password": password
                }
            )
            response.raise_for_status()
            data = response.json()
            self.token = data["access_token"]
            return data
    
    async def get_current_user(self):
        """Get current user information"""
        if not self.token:
            raise ValueError("Not authenticated. Call login() first.")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/auth/me",
                headers={"Authorization": f"Bearer {self.token}"}
            )
            response.raise_for_status()
            return response.json()


async def main():
    client = SnapDevClient()
    
    # Register
    print("Registering user...")
    user = await client.register(
        email="test@example.com",
        password="testpass123",
        full_name="Test User"
    )
    print(f"Registered: {user['email']}")
    
    # Login
    print("\nLogging in...")
    token_data = await client.login(
        email="test@example.com",
        password="testpass123"
    )
    print(f"Token: {token_data['access_token'][:20]}...")
    
    # Get current user
    print("\nGetting current user...")
    current_user = await client.get_current_user()
    print(f"Current user: {current_user['email']}")
    print(f"Full name: {current_user['full_name']}")
    print(f"Role: {current_user['role']}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

### Example 3: JavaScript/TypeScript Client

```typescript
class SnapDevClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(baseUrl: string = "http://localhost:8000") {
    this.baseUrl = baseUrl;
  }

  async register(email: string, password: string, fullName?: string) {
    const response = await fetch(`${this.baseUrl}/api/v1/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email,
        password,
        full_name: fullName,
      }),
    });

    if (!response.ok) {
      throw new Error(`Registration failed: ${response.statusText}`);
    }

    return response.json();
  }

  async login(email: string, password: string) {
    const response = await fetch(`${this.baseUrl}/api/v1/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        username: email,
        password: password,
      }),
    });

    if (!response.ok) {
      throw new Error(`Login failed: ${response.statusText}`);
    }

    const data = await response.json();
    this.token = data.access_token;
    return data;
  }

  async getCurrentUser() {
    if (!this.token) {
      throw new Error("Not authenticated. Call login() first.");
    }

    const response = await fetch(`${this.baseUrl}/api/v1/auth/me`, {
      headers: { Authorization: `Bearer ${this.token}` },
    });

    if (!response.ok) {
      throw new Error(`Failed to get user: ${response.statusText}`);
    }

    return response.json();
  }
}

// Usage
const client = new SnapDevClient();

// Register
const user = await client.register(
  "user@example.com",
  "password123",
  "John Doe"
);
console.log("Registered:", user.email);

// Login
const tokenData = await client.login("user@example.com", "password123");
console.log("Logged in, token:", tokenData.access_token);

// Get current user
const currentUser = await client.getCurrentUser();
console.log("Current user:", currentUser.email);
```

---

## Interactive API Documentation

FastAPI provides interactive API documentation out of the box:

### Swagger UI

Visit: http://localhost:8000/docs

Features:
- Interactive API explorer
- Try out endpoints directly in the browser
- View request/response schemas
- See example values
- Test authentication

### ReDoc

Visit: http://localhost:8000/redoc

Features:
- Clean, readable documentation
- Organized by tags
- Detailed schema information
- Code samples

---

## Rate Limiting

**Phase One:** No rate limiting implemented.

**Future Phases:** Rate limiting will be added to prevent abuse.

---

## CORS Configuration

CORS (Cross-Origin Resource Sharing) is configured to allow requests from:

- `http://localhost:5173` (Vite dev server)
- `http://localhost:3000` (React dev server)

Configure additional origins in `.env`:
```
BACKEND_CORS_ORIGINS=http://localhost:5173,http://localhost:3000,https://yourdomain.com
```

---

## Security Best Practices

### Password Requirements

- Minimum 8 characters
- Stored as bcrypt hash (never plain text)
- Hashed with salt for security

### Token Security

- Tokens expire after 30 minutes (configurable)
- Use HTTPS in production
- Store tokens securely (not in localStorage for sensitive apps)
- Implement token refresh in future phases

### API Security

- All passwords are hashed with bcrypt
- JWT tokens are signed with HS256
- SQL injection protection via SQLAlchemy ORM
- Input validation via Pydantic schemas

---

## Testing the API

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123456"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=test@example.com&password=test123456"

# Get current user (replace TOKEN)
curl http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer TOKEN"
```

### Using httpx (Python)

```python
import httpx
import asyncio

async def test_api():
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # Register
        response = await client.post(
            "/api/v1/auth/register",
            json={"email": "test@example.com", "password": "test123456"}
        )
        print("Register:", response.status_code)
        
        # Login
        response = await client.post(
            "/api/v1/auth/login",
            data={"username": "test@example.com", "password": "test123456"}
        )
        token = response.json()["access_token"]
        print("Login:", response.status_code)
        
        # Get current user
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        print("Current user:", response.json())

asyncio.run(test_api())
```

### Using Postman

1. Import the OpenAPI spec from http://localhost:8000/api/v1/openapi.json
2. Create a new environment with `base_url = http://localhost:8000`
3. Test endpoints using the imported collection

---

## Troubleshooting

### 401 Unauthorized

**Cause:** Missing or invalid token

**Solution:**
- Ensure you're including the `Authorization` header
- Check token format: `Bearer <token>`
- Verify token hasn't expired (30 min default)
- Login again to get a fresh token

### 422 Validation Error

**Cause:** Invalid request data

**Solution:**
- Check request body matches schema
- Ensure email is valid format
- Verify password is at least 8 characters
- Check Content-Type header is correct

### 400 Email Already Registered

**Cause:** Email already exists in database

**Solution:**
- Use a different email address
- Or login with existing credentials

---

## Next Steps

Phase One provides the foundation for authentication. Future phases will add:

- **Phase Two**: Projects, components, and file management
- **Phase Three**: AI integration and code generation
- **Phase Four**: Real-time collaboration
- **Phase Five**: Advanced features and optimization

For more information, see the main [`README.md`](README.md).