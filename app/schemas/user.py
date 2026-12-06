"""
👥 User Schemas
===============

Pydantic schemas for User model - used for:
- Request validation (input)
- Response serialization (output)
- API documentation generation
- Data transfer between layers

Follows FastAPI best practices:
- Separate schemas for create vs. read vs. update
- ORM mode enabled for easy model conversion
- Validation constraints
- Configurable fields
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, validator


# ---------------------------------------------------------
# Create Schema (Input - for creating new users)
# ---------------------------------------------------------


class UserCreate(BaseModel):
    """
    Schema for creating a new user.
    
    Used in POST requests to create a new user.
    All fields are required unless otherwise noted.
    """
    
    email: str = Field(
        ...,
        min_length=5,
        max_length=255,
        description="User's email address",
        example="john.doe@example.com",
    )
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="User's full name",
        example="John Doe",
    )
    
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="User's password (will be hashed)",
        example="securepassword123",
    )
    
    is_active: bool = Field(
        default=True,
        description="Whether the user account should be active",
    )
    
    is_superuser: bool = Field(
        default=False,
        description="Whether the user should have admin privileges",
    )
    
    @validator("email")
    def validate_email_format(cls, v: str) -> str:
        """Validate email format basic check."""
        if "@" not in v:
            raise ValueError("Invalid email format: missing '@'")
        return v.lower()
    
    @validator("password")
    def validate_password_strength(cls, v: str) -> str:
        """Validate password meets minimum requirements."""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        # Check for at least one letter and one number
        has_letter = any(c.isalpha() for c in v)
        has_digit = any(c.isdigit() for c in v)
        if not (has_letter and has_digit):
            raise ValueError(
                "Password must contain at least one letter and one number"
            )
        return v


# ---------------------------------------------------------
# Response Schema (Output - for API responses)
# ---------------------------------------------------------


class UserResponse(BaseModel):
    """
    Schema for user responses.
    
    Used in GET requests to return user data.
    All fields are read-only; ORM mode enabled for model conversion.
    """
    
    id: int
    email: str
    name: str
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime
    
    # Computed/derived fields
    @property
    def initials(self) -> str:
        """Get user's initials."""
        if self.name:
            parts = self.name.split()
            if len(parts) >= 2:
                return f"{parts[0][0].upper}{parts[-1][0].upper}"
            return parts[0][:2].upper()
        return "UU"
    
    class Config:
        """Pydantic configuration for the schema."""
        from_attributes = True  # ORM mode - enables model_dump() from ORM objects
        # alias_generator = to_camel_case  # Optional: camelCase API
        # allow_population_by_field_name = True
        # use_enum_values = True


# ---------------------------------------------------------
# Update Schema (Input - for updating users)
# ---------------------------------------------------------


class UserUpdate(BaseModel):
    """
    Schema for updating a user.
    
    Used in PUT/PATCH requests to update user data.
    All fields are optional - only provided fields will be updated.
    """
    
    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="User's full name",
    )
    
    email: Optional[str] = Field(
        default=None,
        min_length=5,
        max_length=255,
        description="User's email address",
    )
    
    is_active: Optional[bool] = Field(
        default=None,
        description="Whether the user account should be active",
    )
    
    @validator("email", pre=True)
    def validate_email_if_provided(cls, v: Optional[str]) -> Optional[str]:
        """Validate email format if provided."""
        if v is None:
            return v
        if "@" not in v:
            raise ValueError("Invalid email format: missing '@'")
        return v.lower()
    
    @validator("name", pre=True)
    def validate_name_if_provided(cls, v: Optional[str]) -> Optional[str]:
        """Validate name if provided."""
        if v is None:
            return v
        if len(v.strip()) == 0:
            raise ValueError("Name cannot be empty")
        return v.strip()


# ---------------------------------------------------------
# List Schema (Output - for paginated lists)
# ---------------------------------------------------------


class UserList(BaseModel):
    """
    Schema for paginated user lists.
    
    Used when returning lists of users with pagination metadata.
    """
    
    items: List[UserResponse]
    total: int = Field(description="Total number of items")
    page: int = Field(default=1, ge=1, description="Current page number")
    size: int = Field(default=10, ge=1, le=100, description="Items per page")
    pages: int = Field(
        default=0,
        ge=0,
        description="Total number of pages (calculated from total and size)",
    )
    
    class Config:
        from_attributes = True


# ---------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------


def user_from_create_to_model(create_schema: UserCreate, password_hash: str) -> "User":
    """
    Convert a UserCreate schema to a User model instance.
    
    Args:
        create_schema: The UserCreate schema with user data
        password_hash: Hashed password string
        
    Returns:
        User: A User model instance ready for database insertion
    """
    from app.models.user import User
    
    return User(
        email=create_schema.email,
        name=create_schema.name,
        is_active=create_schema.is_active,
        is_superuser=create_schema.is_superuser,
        # Password is set separately by the service layer
    )


def user_model_to_response(model: "User") -> UserResponse:
    """
    Convert a User model instance to a UserResponse schema.
    
    Args:
        model: The User model instance
        
    Returns:
        UserResponse: A response schema with all user data
    """
    return UserResponse(
        id=model.id,
        email=model.email,
        name=model.name,
        is_active=model.is_active,
        is_superuser=model.is_superuser,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


# Alias for convenience
user_router_import = None  # Placeholder for router reference
