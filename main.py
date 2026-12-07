"""
🚀 FastAPI Learning Project - Day 1: Fundamentals
================================================

Basic FastAPI application with root endpoint and health check.
"""

from fastapi import FastAPI

app = FastAPI(
    title="FastAPI Learning Project",
    version="0.1.0",
    description="A comprehensive FastAPI learning project from 0 to production level"
)


@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint - basic health check.
    
    Returns a welcome message.
    """
    return {"message": "Welcome to the FastAPI Learning Project!"}


@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns the API status.
    """
    return {"status": "healthy", "api": "FastAPI"}


@app.get("/info", tags=["root"])
async def info():
    return {"app": "FastAPI Learning", "version": "0.1.0"}


@app.get("/api/info", tags=["root"])
async def api_info():
    """
    API information endpoint.
    
    Returns details about the API version.
    """
    return {
        "api": "FastAPI",
        "version": "0.1.0",
        "description": "FastAPI Learning Project"
    }