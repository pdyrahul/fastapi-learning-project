"""
👥 User Model
=============

SQLAlchemy model representing a user in the system.

This is a core model that demonstrates:
- SQLAlchemy 2.0 style declarations
- Pydantic integration for FastAPI validation
- Relationships and constraints
- Timestamp tracking
- Soft delete support

Usage:
    from app.models.user import User
    from app.core.database import AsyncSessionLocal, get_db
    
    # Create a new user
    async with get_db() as db:
        user = User(name="John Doe", email="john@example.com")
        db.add(user)
        await db.commit()
"""

from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Boolean,
    Index,
)
from sqlalchemy.sql import func

from app.core.database import Base


class User(Base):
    """
    User model representing a system user.
    
    Attributes:
        id: Primary key
        email: User's email address (unique, indexed)
        name: User's full name
        is_active: Whether the user account is active
        is_superuser: Whether the user has admin privileges
        created_at: Timestamp when the user was created
        updated_at: Timestamp when the user was last updated
    """
    
    __tablename__ = "users"
    
    # Primary key
    id: int = Column(
        Integer,
        primary_key=True,
        index=True,
        doc="Unique identifier for the user",
    )
    
    # Email address - unique and indexed for fast lookups
    email: str = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
        doc="User's email address (must be unique)",
    )
    
    # User's full name
    name: str = Column(
        String(100),
        nullable=False,
        default="",
        doc="User's full name",
    )
    
    # Account status flags
    is_active: bool = Column(
        Boolean,
        default=True,
        nullable=False,
        doc="Whether the user account is active",
    )
    
    is_superuser: bool = Column(
        Boolean,
        default=False,
        nullable=False,
        doc="Whether the user has administrative privileges",
    )
    
    # Timestamps
    created_at: datetime = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        doc="Timestamp when the user was created",
    )
    
    updated_at: datetime = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        doc="Timestamp when the user was last updated",
    )
    
    # Soft delete flag (instead of actually deleting rows)
    is_deleted: bool = Column(
        Boolean,
        default=False,
        nullable=False,
        doc="Soft delete flag",
    )
    
    # Database indexes for performance
    __table_args__ = (
        Index(
            "ix_users_email_active",
            "email",
            "is_active",
            unique=True,
        ),
        Index(
            "ix_users_active_deleted",
            "is_active",
            "is_deleted",
        ),
    )
    
    def __repr__(self) -> str:
        """String representation of the User instance."""
        return f"<User(id={self.id}, email={self.email}, name={self.name})>"
    
    def __str__(self) -> str:
        """Official string representation."""
        return self.email or f"User {self.id}"
    
    @property
    def is_valid(self) -> bool:
        """Check if the user account is valid (active and not deleted)."""
        return self.is_active and not self.is_deleted
    
    @property
    def display_name(self) -> str:
        """Get the user's display name."""
        return self.name if self.name else self.email
    
    @property
    def initials(self) -> str:
        """Get the user's initials."""
        if self.name:
            parts = self.name.split()
            if len(parts) >= 2:
                return f"{parts[0][0].upper}{parts[-1][0].upper}"
            return parts[0][:2].upper()
        return "UU"
    
    def activate(self):
        """Activate the user account."""
        self.is_active = True
        self.is_deleted = False
    
    def deactivate(self):
        """Deactivate the user account (soft delete)."""
        self.is_active = False
        self.is_deleted = True
    
    def to_dict(self) -> dict:
        """Convert model to dictionary (for API responses)."""
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "is_active": self.is_active,
            "is_superuser": self.is_superuser,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
