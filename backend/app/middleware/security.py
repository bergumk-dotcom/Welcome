"""
Security headers middleware for enhanced application security.
Implements CORS, CSP, XSS protection, and other security headers.
"""
from typing import Callable, List, Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add security headers to all responses.
    Implements OWASP recommended security headers.
    """
    
    def __init__(
        self,
        app,
        hsts_max_age: int = 31536000,  # 1 year
        frame_options: str = "DENY",
        content_type_options: str = "nosniff",
        xss_protection: str = "1; mode=block",
        referrer_policy: str = "strict-origin-when-cross-origin"
    ):
        """
        Initialize security headers middleware.
        
        Args:
            app: FastAPI application
            hsts_max_age: HSTS max-age in seconds
            frame_options: X-Frame-Options value
            content_type_options: X-Content-Type-Options value
            xss_protection: X-XSS-Protection value
            referrer_policy: Referrer-Policy value
        """
        super().__init__(app)
        self.hsts_max_age = hsts_max_age
        self.frame_options = frame_options
        self.content_type_options = content_type_options
        self.xss_protection = xss_protection
        self.referrer_policy = referrer_policy
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Strict-Transport-Security (HSTS)
        # Forces HTTPS connections
        if settings.ENVIRONMENT == "production":
            response.headers["Strict-Transport-Security"] = (
                f"max-age={self.hsts_max_age}; includeSubDomains; preload"
            )
        
        # X-Frame-Options
        # Prevents clickjacking attacks
        response.headers["X-Frame-Options"] = self.frame_options
        
        # X-Content-Type-Options
        # Prevents MIME type sniffing
        response.headers["X-Content-Type-Options"] = self.content_type_options
        
        # X-XSS-Protection
        # Enables browser XSS protection
        response.headers["X-XSS-Protection"] = self.xss_protection
        
        # Referrer-Policy
        # Controls referrer information
        response.headers["Referrer-Policy"] = self.referrer_policy
        
        # Permissions-Policy (formerly Feature-Policy)
        # Controls browser features
        response.headers["Permissions-Policy"] = (
            "geolocation=(), microphone=(), camera=(), payment=(), usb=(), "
            "magnetometer=(), gyroscope=(), accelerometer=()"
        )
        
        # X-Permitted-Cross-Domain-Policies
        # Restricts cross-domain policies
        response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
        
        return response


class ContentSecurityPolicyMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add Content Security Policy headers.
    Helps prevent XSS, clickjacking, and other code injection attacks.
    """
    
    def __init__(
        self,
        app,
        default_src: List[str] = ["'self'"],
        script_src: List[str] = ["'self'"],
        style_src: List[str] = ["'self'", "'unsafe-inline'"],
        img_src: List[str] = ["'self'", "data:", "https:"],
        font_src: List[str] = ["'self'", "data:"],
        connect_src: List[str] = ["'self'"],
        frame_ancestors: List[str] = ["'none'"],
        base_uri: List[str] = ["'self'"],
        form_action: List[str] = ["'self'"],
        report_uri: Optional[str] = None
    ):
        """
        Initialize CSP middleware.
        
        Args:
            app: FastAPI application
            default_src: Default source list
            script_src: Script source list
            style_src: Style source list
            img_src: Image source list
            font_src: Font source list
            connect_src: Connect source list
            frame_ancestors: Frame ancestors list
            base_uri: Base URI list
            form_action: Form action list
            report_uri: CSP violation report URI
        """
        super().__init__(app)
        self.csp_directives = {
            "default-src": default_src,
            "script-src": script_src,
            "style-src": style_src,
            "img-src": img_src,
            "font-src": font_src,
            "connect-src": connect_src,
            "frame-ancestors": frame_ancestors,
            "base-uri": base_uri,
            "form-action": form_action,
        }
        if report_uri:
            self.csp_directives["report-uri"] = [report_uri]
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Build CSP header
        csp_parts = []
        for directive, sources in self.csp_directives.items():
            if sources:
                csp_parts.append(f"{directive} {' '.join(sources)}")
        
        csp_header = "; ".join(csp_parts)
        
        # Add CSP header
        response.headers["Content-Security-Policy"] = csp_header
        
        # Also add report-only version for testing
        if settings.ENVIRONMENT != "production":
            response.headers["Content-Security-Policy-Report-Only"] = csp_header
        
        return response


class CORSSecurityMiddleware:
    """
    Enhanced CORS middleware with security considerations.
    """
    
    @staticmethod
    def get_cors_middleware(app):
        """
        Get configured CORS middleware.
        
        Returns:
            Configured CORSMiddleware instance
        """
        # Production CORS settings
        if settings.ENVIRONMENT == "production":
            allowed_origins = [
                settings.FRONTEND_URL,
                # Add other production origins
            ]
            allow_credentials = True
            max_age = 3600  # 1 hour
        else:
            # Development CORS settings (more permissive)
            allowed_origins = [
                "http://localhost:3000",
                "http://localhost:5173",
                "http://127.0.0.1:3000",
                "http://127.0.0.1:5173",
            ]
            allow_credentials = True
            max_age = 600  # 10 minutes
        
        return CORSMiddleware(
            app,
            allow_origins=allowed_origins,
            allow_credentials=allow_credentials,
            allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
            allow_headers=[
                "Authorization",
                "Content-Type",
                "X-Request-ID",
                "X-API-Key",
            ],
            expose_headers=[
                "X-Request-ID",
                "X-Process-Time",
                "X-RateLimit-Limit",
                "X-RateLimit-Remaining",
                "X-RateLimit-Reset",
            ],
            max_age=max_age,
        )


class RequestValidationMiddleware(BaseHTTPMiddleware):
    """
    Middleware for request validation and sanitization.
    """
    
    def __init__(
        self,
        app,
        max_content_length: int = 10 * 1024 * 1024,  # 10MB
        blocked_user_agents: Optional[List[str]] = None
    ):
        """
        Initialize request validation middleware.
        
        Args:
            app: FastAPI application
            max_content_length: Maximum request content length
            blocked_user_agents: List of blocked user agent patterns
        """
        super().__init__(app)
        self.max_content_length = max_content_length
        self.blocked_user_agents = blocked_user_agents or []
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Check content length
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > self.max_content_length:
            logger.warning(
                f"Request too large: {request.method} {request.url.path} - {content_length} bytes",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "content_length": content_length
                }
            )
            return Response(
                content='{"detail": "Request entity too large"}',
                status_code=413,
                media_type="application/json"
            )
        
        # Check user agent
        user_agent = request.headers.get("user-agent", "")
        for blocked_pattern in self.blocked_user_agents:
            if blocked_pattern.lower() in user_agent.lower():
                logger.warning(
                    f"Blocked user agent: {user_agent}",
                    extra={
                        "user_agent": user_agent,
                        "path": request.url.path
                    }
                )
                return Response(
                    content='{"detail": "Forbidden"}',
                    status_code=403,
                    media_type="application/json"
                )
        
        # Check for suspicious patterns in path
        suspicious_patterns = [
            "../",  # Path traversal
            "..\\",  # Path traversal (Windows)
            "<script",  # XSS attempt
            "javascript:",  # XSS attempt
            "onerror=",  # XSS attempt
        ]
        
        path = str(request.url.path).lower()
        for pattern in suspicious_patterns:
            if pattern in path:
                logger.warning(
                    f"Suspicious request pattern: {request.url.path}",
                    extra={
                        "pattern": pattern,
                        "path": request.url.path,
                        "client": request.client.host if request.client else None
                    }
                )
                return Response(
                    content='{"detail": "Bad request"}',
                    status_code=400,
                    media_type="application/json"
                )
        
        return await call_next(request)


class IPWhitelistMiddleware(BaseHTTPMiddleware):
    """
    Middleware to restrict access to whitelisted IPs.
    Useful for admin endpoints or internal APIs.
    """
    
    def __init__(
        self,
        app,
        whitelist: List[str],
        protected_paths: List[str]
    ):
        """
        Initialize IP whitelist middleware.
        
        Args:
            app: FastAPI application
            whitelist: List of allowed IP addresses
            protected_paths: List of path prefixes to protect
        """
        super().__init__(app)
        self.whitelist = set(whitelist)
        self.protected_paths = protected_paths
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Check if path is protected
        is_protected = any(
            request.url.path.startswith(path)
            for path in self.protected_paths
        )
        
        if is_protected:
            client_ip = request.client.host if request.client else None
            
            # Check if IP is whitelisted
            if client_ip not in self.whitelist:
                logger.warning(
                    f"Unauthorized IP access attempt: {client_ip} to {request.url.path}",
                    extra={
                        "client_ip": client_ip,
                        "path": request.url.path
                    }
                )
                return Response(
                    content='{"detail": "Access forbidden"}',
                    status_code=403,
                    media_type="application/json"
                )
        
        return await call_next(request)


class SecurityAuditMiddleware(BaseHTTPMiddleware):
    """
    Middleware to audit security-relevant events.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Log security-relevant requests
        security_paths = [
            "/api/v1/auth/login",
            "/api/v1/auth/register",
            "/api/v1/auth/password-reset",
            "/api/v1/admin",
        ]
        
        is_security_relevant = any(
            request.url.path.startswith(path)
            for path in security_paths
        )
        
        if is_security_relevant:
            logger.info(
                f"Security audit: {request.method} {request.url.path}",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "client_ip": request.client.host if request.client else None,
                    "user_agent": request.headers.get("user-agent"),
                }
            )
        
        response = await call_next(request)
        
        # Log failed authentication attempts
        if is_security_relevant and response.status_code in [401, 403]:
            logger.warning(
                f"Failed authentication: {request.method} {request.url.path} - {response.status_code}",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "client_ip": request.client.host if request.client else None,
                }
            )
        
        return response