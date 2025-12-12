#!/usr/bin/env python3
"""
Phase One Setup Verification Script

This script verifies that all Phase One components are properly configured
and ready for development or production deployment.

Usage:
    python verify_setup.py
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"


class VerificationResult:
    """Container for verification results"""
    def __init__(self):
        self.checks: List[Tuple[str, bool, str]] = []
        self.warnings: List[str] = []
    
    def add_check(self, name: str, passed: bool, message: str = ""):
        """Add a verification check result"""
        self.checks.append((name, passed, message))
    
    def add_warning(self, message: str):
        """Add a warning message"""
        self.warnings.append(message)
    
    @property
    def all_passed(self) -> bool:
        """Check if all verifications passed"""
        return all(passed for _, passed, _ in self.checks)
    
    @property
    def passed_count(self) -> int:
        """Count of passed checks"""
        return sum(1 for _, passed, _ in self.checks if passed)
    
    @property
    def failed_count(self) -> int:
        """Count of failed checks"""
        return sum(1 for _, passed, _ in self.checks if not passed)


def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{BOLD}{BLUE}{'=' * 70}{RESET}")
    print(f"{BOLD}{BLUE}{text.center(70)}{RESET}")
    print(f"{BOLD}{BLUE}{'=' * 70}{RESET}\n")


def print_check(name: str, passed: bool, message: str = ""):
    """Print a check result"""
    status = f"{GREEN}✓ PASS{RESET}" if passed else f"{RED}✗ FAIL{RESET}"
    print(f"{status} {name}")
    if message:
        indent = "       "
        print(f"{indent}{YELLOW}{message}{RESET}")


def check_python_version() -> Tuple[bool, str]:
    """Verify Python version is 3.11+"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 11:
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    return False, f"Python {version.major}.{version.minor}.{version.micro} (requires 3.11+)"


def check_file_exists(filepath: str) -> Tuple[bool, str]:
    """Check if a file exists"""
    path = Path(filepath)
    if path.exists():
        return True, f"Found at {filepath}"
    return False, f"Missing: {filepath}"


def check_env_file() -> Tuple[bool, str]:
    """Check if .env file exists and has required variables"""
    if not Path(".env").exists():
        return False, ".env file not found. Copy .env.example to .env"
    
    required_vars = [
        "DATABASE_URL",
        "REDIS_URL",
        "ELASTICSEARCH_URL",
        "SECRET_KEY"
    ]
    
    missing_vars = []
    with open(".env", "r") as f:
        content = f.read()
        for var in required_vars:
            if f"{var}=" not in content:
                missing_vars.append(var)
    
    if missing_vars:
        return False, f"Missing variables: {', '.join(missing_vars)}"
    
    return True, "All required environment variables present"


def check_dependencies() -> Tuple[bool, str]:
    """Check if required Python packages are installed"""
    required_packages = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "asyncpg",
        "alembic",
        "redis",
        "elasticsearch",
        "pytest",
        "httpx"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        return False, f"Missing packages: {', '.join(missing_packages)}"
    
    return True, "All required packages installed"


async def check_database_connection() -> Tuple[bool, str]:
    """Check PostgreSQL database connection"""
    try:
        from sqlalchemy.ext.asyncio import create_async_engine
        from app.core.config import settings
        
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async with engine.begin() as conn:
            await conn.run_sync(lambda _: None)
        await engine.dispose()
        
        return True, "PostgreSQL connection successful"
    except Exception as e:
        return False, f"PostgreSQL connection failed: {str(e)}"


async def check_redis_connection() -> Tuple[bool, str]:
    """Check Redis connection"""
    try:
        import redis.asyncio as redis
        from app.core.config import settings
        
        client = redis.from_url(settings.REDIS_URL)
        await client.ping()
        await client.close()
        
        return True, "Redis connection successful"
    except Exception as e:
        return False, f"Redis connection failed: {str(e)}"


async def check_elasticsearch_connection() -> Tuple[bool, str]:
    """Check Elasticsearch connection"""
    try:
        from elasticsearch import AsyncElasticsearch
        from app.core.config import settings
        
        es = AsyncElasticsearch([settings.ELASTICSEARCH_URL])
        info = await es.info()
        await es.close()
        
        version = info.get("version", {}).get("number", "unknown")
        return True, f"Elasticsearch connection successful (v{version})"
    except Exception as e:
        return False, f"Elasticsearch connection failed: {str(e)}"


async def check_migrations() -> Tuple[bool, str]:
    """Check if migrations can be run"""
    try:
        from alembic.config import Config
        from alembic import command
        
        alembic_cfg = Config("alembic.ini")
        
        # Check if alembic is configured
        if not Path("alembic").exists():
            return False, "Alembic directory not found"
        
        return True, "Alembic migrations configured"
    except Exception as e:
        return False, f"Migration check failed: {str(e)}"


async def check_app_imports() -> Tuple[bool, str]:
    """Check if main application modules can be imported"""
    try:
        from app.main import app
        from app.core.config import settings
        from app.core.security import create_access_token, verify_password
        from app.models.user import User
        from app.crud.user import create_user, authenticate_user
        
        return True, "All core modules import successfully"
    except Exception as e:
        return False, f"Import failed: {str(e)}"


async def run_quick_health_check() -> Tuple[bool, str]:
    """Run a quick health check on the application"""
    try:
        from app.main import app
        from httpx import AsyncClient
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")
            if response.status_code == 200:
                return True, "Application health check passed"
            return False, f"Health check returned status {response.status_code}"
    except Exception as e:
        return False, f"Health check failed: {str(e)}"


async def verify_setup() -> VerificationResult:
    """Run all verification checks"""
    result = VerificationResult()
    
    print_header("Phase One Setup Verification")
    
    # Check Python version
    print(f"{BOLD}Checking Python Environment...{RESET}")
    passed, msg = check_python_version()
    result.add_check("Python Version (3.11+)", passed, msg)
    print_check("Python Version (3.11+)", passed, msg)
    
    # Check project structure
    print(f"\n{BOLD}Checking Project Structure...{RESET}")
    files_to_check = [
        "requirements.txt",
        ".env.example",
        "alembic.ini",
        "docker-compose.yml",
        "pytest.ini",
        "app/main.py",
        "app/core/config.py",
        "app/core/security.py",
        "app/models/user.py",
        "app/api/v1/endpoints/auth.py"
    ]
    
    for filepath in files_to_check:
        passed, msg = check_file_exists(filepath)
        result.add_check(f"File: {filepath}", passed, msg)
        print_check(f"File: {filepath}", passed, msg)
    
    # Check environment configuration
    print(f"\n{BOLD}Checking Environment Configuration...{RESET}")
    passed, msg = check_env_file()
    result.add_check("Environment Variables", passed, msg)
    print_check("Environment Variables", passed, msg)
    if not passed:
        result.add_warning("Run: cp .env.example .env and configure variables")
    
    # Check dependencies
    print(f"\n{BOLD}Checking Dependencies...{RESET}")
    passed, msg = check_dependencies()
    result.add_check("Python Packages", passed, msg)
    print_check("Python Packages", passed, msg)
    if not passed:
        result.add_warning("Run: pip install -r requirements.txt")
    
    # Check application imports
    print(f"\n{BOLD}Checking Application Modules...{RESET}")
    passed, msg = await check_app_imports()
    result.add_check("Core Module Imports", passed, msg)
    print_check("Core Module Imports", passed, msg)
    
    # Check migrations
    passed, msg = await check_migrations()
    result.add_check("Database Migrations", passed, msg)
    print_check("Database Migrations", passed, msg)
    
    # Check service connections (only if dependencies are installed)
    if result.passed_count >= 10:  # Basic checks passed
        print(f"\n{BOLD}Checking Service Connections...{RESET}")
        print(f"{YELLOW}Note: Services must be running (docker-compose up -d){RESET}\n")
        
        passed, msg = await check_database_connection()
        result.add_check("PostgreSQL Connection", passed, msg)
        print_check("PostgreSQL Connection", passed, msg)
        if not passed:
            result.add_warning("Start PostgreSQL: docker-compose up -d postgres")
        
        passed, msg = await check_redis_connection()
        result.add_check("Redis Connection", passed, msg)
        print_check("Redis Connection", passed, msg)
        if not passed:
            result.add_warning("Start Redis: docker-compose up -d redis")
        
        passed, msg = await check_elasticsearch_connection()
        result.add_check("Elasticsearch Connection", passed, msg)
        print_check("Elasticsearch Connection", passed, msg)
        if not passed:
            result.add_warning("Start Elasticsearch: docker-compose up -d elasticsearch")
        
        # Run health check
        passed, msg = await run_quick_health_check()
        result.add_check("Application Health Check", passed, msg)
        print_check("Application Health Check", passed, msg)
    
    return result


def print_summary(result: VerificationResult):
    """Print verification summary"""
    print_header("Verification Summary")
    
    total = len(result.checks)
    passed = result.passed_count
    failed = result.failed_count
    
    print(f"Total Checks: {total}")
    print(f"{GREEN}Passed: {passed}{RESET}")
    print(f"{RED}Failed: {failed}{RESET}")
    
    if result.warnings:
        print(f"\n{BOLD}{YELLOW}Warnings and Recommendations:{RESET}")
        for i, warning in enumerate(result.warnings, 1):
            print(f"{i}. {warning}")
    
    print()
    if result.all_passed:
        print(f"{BOLD}{GREEN}{'=' * 70}{RESET}")
        print(f"{BOLD}{GREEN}✓ All checks passed! Phase One is ready.{RESET}")
        print(f"{BOLD}{GREEN}{'=' * 70}{RESET}")
        print(f"\n{BOLD}Next Steps:{RESET}")
        print("1. Run migrations: alembic upgrade head")
        print("2. Start the server: uvicorn app.main:app --reload")
        print("3. Visit API docs: http://localhost:8000/docs")
        print("4. Run tests: pytest")
    else:
        print(f"{BOLD}{RED}{'=' * 70}{RESET}")
        print(f"{BOLD}{RED}✗ Some checks failed. Please fix the issues above.{RESET}")
        print(f"{BOLD}{RED}{'=' * 70}{RESET}")
        print(f"\n{BOLD}Quick Fix Guide:{RESET}")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Configure environment: cp .env.example .env")
        print("3. Start services: docker-compose up -d")
        print("4. Run this script again: python verify_setup.py")


async def main():
    """Main entry point"""
    try:
        result = await verify_setup()
        print_summary(result)
        
        # Exit with appropriate code
        sys.exit(0 if result.all_passed else 1)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Verification cancelled by user{RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{RED}Unexpected error: {e}{RESET}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())