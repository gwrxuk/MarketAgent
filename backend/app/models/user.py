"""
User Model
"""
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class User(Base):
    """User account model"""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    
    # Profile
    full_name = Column(String(255))
    avatar_url = Column(Text)
    bio = Column(Text)
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_creator = Column(Boolean, default=False)  # Marketplace creator status
    
    # Subscription
    subscription_tier = Column(String(50), default="free")  # free, pro, enterprise
    subscription_expires_at = Column(DateTime)
    
    # Stats
    total_agents_created = Column(Integer, default=0)
    total_trades_executed = Column(Integer, default=0)
    creator_earnings = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login_at = Column(DateTime)
    
    # Relationships
    agents = relationship("Agent", back_populates="owner", cascade="all, delete-orphan")
    templates = relationship("Template", back_populates="creator", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username}>"

