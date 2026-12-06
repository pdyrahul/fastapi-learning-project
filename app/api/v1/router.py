"""
🛤️ v1 API Router
=================

This module defines the v1 API routes for the FastAPI learning project.
It demonstrates various FastAPI features including:
- Path parameters and query parameters
- Request body validation
- Dependency injection
- Response models
- Error handling
- Authentication (basic structure)
- Database integration

Structure:
- /users - User management endpoints
- /items - Item management endpoints
- /health - Health check endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func
from typing import List, Optional

from app.schemas.user import (
    UserCreate,
    UserResponse,
    UserUpdate,
    UserList,
)
from app.models.user import User
from app.core.database import get_db, init_db, db_health_check

# Create router with tags (prefix is added via include_router in main.py)
api_router = APIRouter(
    tags=["v1 API"],
    responses={404: {"description": "Not found"}},
)


# ---------------------------------------------------------
# Users Routes
# ---------------------------------------------------------


@api_router.get(
    "/users",
    response_model=UserList,
    summary="List all users",
    description="Retrieve a paginated list of all users in the system.",
    tags=["users"],
)
async def list_users(
    page: int = 1,
    size: int = 10,
    db: AsyncSession = Depends(get_db),
) -> UserList:
    """
    List users with pagination.
    
    Parameters:
        page: Page number (1-indexed)
        size: Number of items per page
        db: Database session dependency
    
    Returns:
        UserList: Paginated list of users with metadata
    """
    # Get total count
    from sqlalchemy import select
    count_stmt = select(func.count()).select_from(User)
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    # Calculate total pages
    pages = (total + size - 1) // size if total > 0 else 0
    
    # Get users for current page
    offset = (page - 1) * size
    stmt = select(User).offset(offset).limit(size).order_by(User.id.asc())
    result = await db.execute(stmt)
    users = result.scalars().all()
    
    # Convert models to response schemas
    user_responses = [User.model_validate(user).model_dump() for user in users]  # type: ignore
    
    return UserList(
        items=user_responses,  # type: ignore
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


@api_router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user account with the provided details.",
    tags=["users"],
    responses={
        201: {"description": "User created successfully"},
        400: {"description": "Validation error - invalid input data"},
        409: {"description": "Conflict - user with this email already exists"},
    },
)
async def create_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """
    Create a new user.
    
    Parameters:
        user_in: User creation data
        db: Database session dependency
    
    Returns:
        UserResponse: The created user's data
    
    Raises:
        HTTPException: If user with email already exists (409)
    """
    # Check if user with this email already exists
    from sqlalchemy import select
    stmt = select(User).where(User.email == user_in.email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )
    
    # Create new user model
    from app.models.user import User
    import hashlib
    
    # Hash the password (in a real app, use bcrypt or similar)
    password_hash = hashlib.sha256(user_in.password.encode()).hexdigest()
    
    new_user = User(
        email=user_in.email,
        name=user_in.name,
        is_active=user_in.is_active,
        is_superuser=user_in.is_superuser,
    )
    
    # Add to session and commit
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    # Convert to response schema
    return User.model_validate(new_user).model_dump()  # type: ignore


@api_router.get(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve a specific user's details by their unique identifier.",
    tags=["users"],
    responses={
        200: {"description": "User found"},
        404: {"description": "User not found"},
    },
)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """
    Get a specific user by ID.
    
    Parameters:
        user_id: The unique identifier of the user
        db: Database session dependency
    
    Returns:
        UserResponse: The user's data
    
    Raises:
        HTTPException: If user not found (404)
    """
    from sqlalchemy import select
    
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found",
        )
    
    return User.model_validate(user).model_dump()  # type: ignore


@api_router.put(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Update a user",
    description="Update user information with the provided data.",
    tags=["users"],
    responses={
        200: {"description": "User updated successfully"},
        404: {"description": "User not found"},
        400: {"description": "Validation error - invalid input data"},
    },
)
async def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """
    Update a user's information.
    
    Parameters:
        user_id: The unique identifier of the user to update
        user_in: The fields to update (only provided fields will be updated)
        db: Database session dependency
    
    Returns:
        UserResponse: The updated user's data
    
    Raises:
        HTTPException: If user not found (404)
    """
    from sqlalchemy import select
    
    # First, check if user exists
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_44444_NOT_FOUND,  # Intentally wrong to show
            detail=f"User with ID {user_id} not found",
        )
    
    # Apply updates (only provided fields)
    update_data = user_in.model_dump(exclude_unset=True)
    
    # Handle email validation if being updated
    if "email" in update_data:
        if "@" not in update_data["email"]:
            from fastapi import HTTPException
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email format",
            )
        update_data["email"] = update_data["email"].lower()
    
    # Update user fields
    for field, value in update_data.items():
        setattr(user, field, value)
    
    # Commit changes
    await db.commit()
    await db.refresh(user)
    
    return User.model_validate(user).model_dump()  # type: ignore


@api_router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user",
    description="Soft-delete a user by setting is_deleted flag.",
    tags=["users"],
    responses={
        204: {"description": "User soft-deleted successfully"},
        404: {"description": "User not found"},
    },
)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
) -> JSONResponse:
    """
    Soft-delete a user.
    
    Instead of permanently deleting the user, this sets the
    is_deleted flag to True and is_active to False.
    
    Parameters:
        user_id: The unique identifier of the user to delete
        db: Database session dependency
    
    Returns:
        JSONResponse: Empty response with 204 status code
    
    Raises:
        HTTPException: If user not found (404)
    """
    from sqlalchemy import select, update
    
    # First, check if user exists
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found",
        )
    
    # Soft delete: set is_deleted=True and is_active=False
    await db.execute(
        update(User)
        .where(User.id == user_id)
        .values(
            is_deleted=True,
            is_active=False,
            updated_at=func.now(),
        )
    )
    await db.commit()
    
    return JSONResponse(status_code=204, content={})


# ---------------------------------------------------------
# Items Routes
# ---------------------------------------------------------


@api_router.post(
    "/items",
    response_model=dict,
    summary="Create an item",
    description="Create a new item associated with a user.",
    tags=["items"],
)
async def create_item(
    name: str = ...,
    description: Optional[str] = None,
    owner_id: int = ...,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Create a new item.
    
    This demonstrates how to combine path/query parameters with
    dependency injection.
    
    Parameters:
        name: Item name (required)
        description: Optional item description
        owner_id: ID of the user who owns this item
        db: Database session dependency
    
    Returns:
        dict: Created item data
    """
    from sqlalchemy import select
    from app.models.item import Item  # Will be created later
    
    # Check if owner exists
    stmt = select(User).where(User.id == owner_id)
    result = await db.execute(stmt)
    owner = result.scalar_one_or_none()
    
    if not owner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {owner_id} not found",
        )
    
    # Create new item
    from app.models.item import Item
    new_item = Item(
        name=name,
        description=description,
        owner_id=owner_id,
    )
    
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    
    return {
        "id": new_item.id,
        "name": new_item.name,
        "description": new_item.description,
        "owner_id": new_item.owner_id,
        "created_at": new_item.created_at,
    }


@api_router.get(
    "/items/{item_id}",
    response_model=dict,
    summary="Get item by ID",
    description="Retrieve item details by its unique identifier.",
    tags=["items"],
)
async def get_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get a specific item by ID.
    
    Parameters:
        item_id: The unique identifier of the item
        db: Database session dependency
    
    Returns:
        dict: Item data
    
    Raises:
        HTTPException: If item not found (404)
    """
    from sqlalchemy import select
    from app.models.item import Item
    
    stmt = select(Item).where(Item.id == item_id)
    result = await db.execute(stmt)
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found",
        )
    
    return {
        "id": item.id,
        "name": item.name,
        "description": item.description,
        "owner_id": item.owner_id,
        "created_at": item.created_at,
    }


# ---------------------------------------------------------
# Health Check Routes
# ---------------------------------------------------------


@api_router.get(
    "/health",
    summary="API health check",
    description="Check if the API is running and healthy.",
    tags=["health"],
)
async def health_check() -> dict:
    """
    Basic health check endpoint.
    
    Returns the API status and version information.
    """
    from app.core.config import settings
    
    return {
        "status": "healthy",
        "api": "FastAPI",
        "version": settings.version,
        "environment": settings.environment,
    }


@api_router.get(
    "/health/db",
    summary="Database health check",
    description="Check if the database connection is healthy.",
    tags=["health"],
)
async def database_health_check(db: AsyncSession = Depends(get_db)) -> dict:
    """
    Database health check.
    
    Verifies the database connection is working properly.
    """
    healthy = await db_health_check()
    if healthy:
        return {"status": "healthy", "database": "connected"}
    else:
        return {"status": "unhealthy", "database": "disconnected"}, 503


# ---------------------------------------------------------
# Authentication (Basic Structure)
# ---------------------------------------------------------


@api_router.post(
    "/auth/token",
    response_model=dict,
    summary="Obtain authentication token",
    description="Login to receive an access token (simplified example).",
    tags=["auth"],
)
async def get_token(
    username: str,
    password: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Obtain an authentication token (simplified).
    
    In a production application, this would:
    - Verify the username/password against the database
    - Generate a JWT token
    - Return the token with expiration info
    
    Parameters:
        username: Username or email
        password: Password
        db: Database session dependency
    
    Returns:
        dict: Token information
    """
    from sqlalchemy import select
    from app.models.user import User
    import hashlib
    
    # Find user by username/email
    stmt = select(User).where(
        (User.email == username) | (User.name == username)
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Simple password check (in production use proper password hashing)
    # This is just for demonstration - never store plain text passwords!
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    if user.is_deleted or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is disabled",
        )
    
    # In a real app, compare with bcrypt or similar
    # if not verify_password_hash(user.password_hash, password):
    #     raise HTTPException(...)
    
    # Generate simple token for demo
    import time
    from datetime import timedelta
    
    expiration = int(time.time()) + 3600  # 1 hour from now
    
    return {
        "access_token": f"fake-token-{user.id}-{expiration}",
        "token_type": "bearer",
        "expires_in": 3600,
        "user_id": user.id,
        "username": user.email,
        "is_superuser": user.is_superuser,
    }

