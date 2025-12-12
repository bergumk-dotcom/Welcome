"""
Performance middleware for request timing, compression, and tracking.
"""
import time
import gzip
import uuid
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp
import logging

logger = logging.getLogger(__name__)


class RequestTimingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to track request timing and add timing headers.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Record start time
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Add timing header
        response.headers["X-Process-Time"] = f"{duration:.4f}"
        
        # Log slow requests
        if duration > 1.0:  # Log requests taking more than 1 second
            logger.warning(
                f"Slow request: {request.method} {request.url.path} took {duration:.2f}s",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "duration": duration,
                    "status_code": response.status_code
                }
            )
        
        return response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add unique request ID for tracking.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate or extract request ID
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        
        # Store in request state for access in endpoints
        request.state.request_id = request_id
        
        # Process request
        response = await call_next(request)
        
        # Add request ID to response
        response.headers["X-Request-ID"] = request_id
        
        return response


class CompressionMiddleware:
    """
    Middleware for gzip compression of responses.
    Only compresses responses larger than minimum size.
    """
    
    def __init__(
        self,
        app: ASGIApp,
        minimum_size: int = 500,
        compresslevel: int = 6
    ):
        """
        Initialize compression middleware.
        
        Args:
            app: ASGI application
            minimum_size: Minimum response size to compress (bytes)
            compresslevel: Compression level (1-9, higher = better compression)
        """
        self.app = app
        self.minimum_size = minimum_size
        self.compresslevel = compresslevel
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        # Check if client accepts gzip
        headers = Headers(scope=scope)
        accept_encoding = headers.get("accept-encoding", "")
        
        if "gzip" not in accept_encoding.lower():
            await self.app(scope, receive, send)
            return
        
        # Wrap send to compress response
        response_started = False
        response_body = bytearray()
        
        async def send_wrapper(message):
            nonlocal response_started, response_body
            
            if message["type"] == "http.response.start":
                response_started = True
                # Store headers for later
                self.response_headers = MutableHeaders(raw=message["headers"])
            
            elif message["type"] == "http.response.body":
                # Accumulate body
                body = message.get("body", b"")
                if body:
                    response_body.extend(body)
                
                # If this is the last chunk, compress and send
                if not message.get("more_body", False):
                    # Check if we should compress
                    content_type = self.response_headers.get("content-type", "")
                    should_compress = (
                        len(response_body) >= self.minimum_size and
                        self._should_compress_content_type(content_type)
                    )
                    
                    if should_compress:
                        # Compress body
                        compressed_body = gzip.compress(
                            bytes(response_body),
                            compresslevel=self.compresslevel
                        )
                        
                        # Update headers
                        self.response_headers["content-encoding"] = "gzip"
                        self.response_headers["content-length"] = str(len(compressed_body))
                        self.response_headers["vary"] = "Accept-Encoding"
                        
                        # Send compressed response
                        await send({
                            "type": "http.response.start",
                            "status": message.get("status", 200),
                            "headers": self.response_headers.raw
                        })
                        await send({
                            "type": "http.response.body",
                            "body": compressed_body
                        })
                    else:
                        # Send uncompressed response
                        await send({
                            "type": "http.response.start",
                            "status": message.get("status", 200),
                            "headers": self.response_headers.raw
                        })
                        await send({
                            "type": "http.response.body",
                            "body": bytes(response_body)
                        })
            else:
                await send(message)
        
        await self.app(scope, receive, send_wrapper)
    
    def _should_compress_content_type(self, content_type: str) -> bool:
        """Check if content type should be compressed."""
        compressible_types = [
            "text/",
            "application/json",
            "application/javascript",
            "application/xml",
            "application/x-javascript",
        ]
        return any(content_type.startswith(ct) for ct in compressible_types)


class PerformanceLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for detailed performance logging.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Get request ID if available
        request_id = getattr(request.state, "request_id", "unknown")
        
        # Log request start
        logger.info(
            f"Request started: {request.method} {request.url.path}",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "query_params": str(request.query_params),
                "client_host": request.client.host if request.client else None
            }
        )
        
        # Record start time
        start_time = time.time()
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate duration
            duration = time.time() - start_time
            
            # Log request completion
            logger.info(
                f"Request completed: {request.method} {request.url.path} - {response.status_code}",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration": duration
                }
            )
            
            return response
        
        except Exception as e:
            # Calculate duration
            duration = time.time() - start_time
            
            # Log error
            logger.error(
                f"Request failed: {request.method} {request.url.path}",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "duration": duration,
                    "error": str(e)
                },
                exc_info=True
            )
            
            raise


class CacheControlMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add cache control headers.
    """
    
    def __init__(self, app, default_max_age: int = 300):
        """
        Initialize cache control middleware.
        
        Args:
            app: FastAPI application
            default_max_age: Default max-age in seconds
        """
        super().__init__(app)
        self.default_max_age = default_max_age
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Don't cache error responses
        if response.status_code >= 400:
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
            return response
        
        # Add cache headers for successful responses
        if request.method == "GET":
            # Check if endpoint has custom cache settings
            if not response.headers.get("Cache-Control"):
                # Static content gets longer cache
                if any(ext in request.url.path for ext in [".js", ".css", ".png", ".jpg", ".svg"]):
                    response.headers["Cache-Control"] = f"public, max-age=86400"  # 24 hours
                else:
                    # API responses get shorter cache
                    response.headers["Cache-Control"] = f"public, max-age={self.default_max_age}"
        else:
            # Don't cache non-GET requests
            response.headers["Cache-Control"] = "no-cache"
        
        return response


class ResponseSizeLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware to limit response size and warn about large responses.
    """
    
    def __init__(self, app, max_size: int = 10 * 1024 * 1024):  # 10MB default
        """
        Initialize response size limit middleware.
        
        Args:
            app: FastAPI application
            max_size: Maximum response size in bytes
        """
        super().__init__(app)
        self.max_size = max_size
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Check response size
        content_length = response.headers.get("content-length")
        if content_length:
            size = int(content_length)
            
            # Warn about large responses
            if size > 1024 * 1024:  # 1MB
                logger.warning(
                    f"Large response: {request.method} {request.url.path} - {size / 1024 / 1024:.2f}MB",
                    extra={
                        "method": request.method,
                        "path": request.url.path,
                        "size_mb": size / 1024 / 1024
                    }
                )
            
            # Reject responses that are too large
            if size > self.max_size:
                logger.error(
                    f"Response too large: {request.method} {request.url.path} - {size / 1024 / 1024:.2f}MB",
                    extra={
                        "method": request.method,
                        "path": request.url.path,
                        "size_mb": size / 1024 / 1024
                    }
                )
                # In production, you might want to return an error response
        
        return response