"""
📝 FastAPI Logging Middleware
=============================

Middleware for request/response logging, timing, and monitoring.

Features:
- Request/response logging with timing
- Performance monitoring
- Request ID tracking
- Error logging
- Configurable log levels
"""

import time
import uuid
import logging
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from fastapi import Request, Response
from typing import Callable

# Configure logger
logger = logging.getLogger("fastapi-learning")
logger.setLevel(logging.INFO)

# Avoid duplicate logging if already configured
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that logs each request with timing and request ID.
    
    Features:
    - Generates unique Request ID for each request
    - Logs request method, path, and client info
    - Logs response status code and processing time
    - Logs errors with stack traces
    """
    
    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """
        Process the request and log timing information.
        
        Args:
            request: The incoming FastAPI Request
            call_next: The next middleware/route handler
            
        Returns:
            Response: The FastAPI Response
        """
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        
        # Add request ID to request state for use in handlers
        request.state.request_id = request_id
        
        # Record start time
        start_time = time.time()
        
        # Log incoming request (excluding large bodies)
        logger.info(
            f"🔵 REQUEST [{request_id}] "
            f"{request.method} {request.url.path} "
            f"from {request.client.host if request.client else 'unknown'}"
        )
        
        # Process the request
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Add request ID to response header
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(round(process_time, 4))
            
            # Log response
            logger.info(
                f"🟢 RESPONSE [{request_id}] "
                f"{response.status_code} "
                f"- {process_time:.4f}s"
            )
            
            return response
            
        except Exception as e:
            # Log any errors that occur during request processing
            process_time = time.time() - start_time
            logger.error(
                f"❌ ERROR [{request_id}] "
                f"{str(e)} "
                f"- {process_time:.4f}s",
                exc_info=True,
            )
            # Re-raise the exception
            raise


# ---------------------------------------------------------
# Performance Middleware
# ---------------------------------------------------------


class PerformanceMonitoringMiddleware(BaseHTTPMiddleware):
    """
    Middleware for performance monitoring and profiling.
    
    Tracks:
    - Request processing time
    - Response size
    - Endpoint performance metrics
    """
    
    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """
        Monitor request performance.
        
        Args:
            request: The incoming FastAPI Request
            call_next: The next middleware/route handler
            
        Returns:
            Response: The FastAPI Response with performance headers
        """
        start_time = time.time()
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        
        # Add performance headers
        response.headers["X-Response-Time"] = str(round(process_time, 3))
        response.headers["X-Content-Length"] = str(len(response.body))
        
        # Log slow requests (threshold: > 1 second)
        if process_time > 1.0:
            logger.warning(
                f"⚠️ SLOW REQUEST: {request.method} {request.url.path} "
                f"- {process_time:.3f}s"
            )
        
        return response


# ---------------------------------------------------------
# Security Headers Middleware
# ---------------------------------------------------------


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware for adding security headers to all responses.
    
    Implements additional security headers beyond what FastAPI/CORS provides:
    - X-Content-Type-Options: nosniff
    - X-Frame-Options: DENY
    - X-XSS-Protection: 1; mode=block
    - Referrer-Policy: strict-origin-when-cross-origin
    """
    
    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """
        Add security headers to the response.
        
        Args:
            request: The incoming FastAPI Request
            call_next: The next middleware/route handler
            
        Returns:
            Response: The response with security headers added
        """
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # CSP - can be customized per application
        # response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        return response


# ---------------------------------------------------------
# Middleware Factory Functions
# ---------------------------------------------------------


def add_logging_middleware(app) -> None:
    """
    Add logging middleware to a FastAPI application.
    
    Args:
        app: The FastAPI application instance
    """
    from app.middleware.logging import LoggingMiddleware
    app.add_middleware(LoggingMiddleware)


def add_performance_middleware(app) -> None:
    """
    Add performance monitoring middleware to a FastAPI application.
    
    Args:
        app: The FastAPI application instance
    """
    from app.middleware.performance import PerformanceMonitoringMiddleware
    app.add_middleware(PerformanceMonitoringMiddleware)


def add_security_headers_middleware(app) -> None:
    """
    Add security headers middleware to a FastAPI application.
    
    Args:
        app: The FastAPI application instance
    """
    from app.middleware.security import SecurityHeadersMiddleware
    app.add_middleware(SecurityHeadersMiddleware)


# Middleware utilities

def get_request_id(request) -> str:
    """
    Get the request ID from the request state.
    
    Args:
        request: The FastAPI Request object
        
    Returns:
        str: The unique request ID
    """
    return getattr(request.state, "request_id", "unknown")


def get_process_time(request) -> float:
    """
    Get the request processing time.
    
    Args:
        request: The FastAPI Request object
        
    Returns:
        float: Processing time in seconds
    """
    # This would typically be stored during request processing
    # For now, return 0 or get from context
    return 0.0
