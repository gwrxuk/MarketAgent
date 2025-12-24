"""
Marketplace Models for Agent Templates
"""
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, Text, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum

from app.core.database import Base


class TemplateCategory(str, enum.Enum):
    """Template categories for marketplace"""
    CRYPTO_SPOT = "crypto_spot"
    CRYPTO_FUTURES = "crypto_futures"
    STOCKS = "stocks"
    OPTIONS = "options"
    PREDICTION_MARKETS = "prediction_markets"
    SPORTS_BETTING = "sports_betting"
    DEFI = "defi"
    NFT = "nft"
    ARBITRAGE = "arbitrage"
    SENTIMENT = "sentiment"
    WHALE_TRACKING = "whale_tracking"


class TemplateRiskLevel(str, enum.Enum):
    """Risk level classification"""
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"
    DEGEN = "degen"


class Template(Base):
    """Battle-tested agent template for marketplace"""
    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Basic info
    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, index=True)
    tagline = Column(String(500))
    description = Column(Text)
    readme = Column(Text)  # Markdown documentation
    
    # Media
    thumbnail_url = Column(Text)
    preview_images = Column(JSON, default=[])
    demo_video_url = Column(Text)
    
    # Categorization
    category = Column(Enum(TemplateCategory), nullable=False)
    risk_level = Column(Enum(TemplateRiskLevel), default=TemplateRiskLevel.MODERATE)
    tags = Column(JSON, default=[])
    
    # The actual strategy workflow
    workflow_config = Column(JSON, nullable=False)
    default_settings = Column(JSON, default={})
    
    # Requirements
    required_exchanges = Column(JSON, default=[])
    required_data_sources = Column(JSON, default=[])
    minimum_capital = Column(Float, default=100.0)
    
    # Pricing
    is_free = Column(Boolean, default=False)
    price_usd = Column(Float, default=0.0)
    subscription_monthly = Column(Float)  # Optional monthly subscription
    
    # Performance claims (verified by platform)
    backtested_roi = Column(Float)
    backtested_sharpe = Column(Float)
    backtested_max_drawdown = Column(Float)
    backtest_period_days = Column(Integer)
    live_performance_verified = Column(Boolean, default=False)
    
    # Stats
    total_users = Column(Integer, default=0)
    total_revenue = Column(Float, default=0.0)
    active_agents = Column(Integer, default=0)
    
    # Status
    is_published = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)  # Platform verified
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = Column(DateTime)
    
    # Relationships
    creator = relationship("User", back_populates="templates")
    reviews = relationship("TemplateReview", back_populates="template", cascade="all, delete-orphan")
    purchases = relationship("TemplatePurchase", back_populates="template", cascade="all, delete-orphan")


class TemplateReview(Base):
    """User reviews for templates"""
    __tablename__ = "template_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    rating = Column(Integer, nullable=False)  # 1-5 stars
    title = Column(String(255))
    content = Column(Text)
    
    # Verified purchase
    is_verified_purchase = Column(Boolean, default=False)
    
    # Performance sharing (optional)
    reported_roi = Column(Float)
    usage_days = Column(Integer)
    
    # Helpful votes
    helpful_votes = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    template = relationship("Template", back_populates="reviews")


class TemplatePurchase(Base):
    """Record of template purchases"""
    __tablename__ = "template_purchases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Purchase details
    purchase_type = Column(String(50))  # "one_time", "subscription"
    amount_paid = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    
    # Payment info
    payment_provider = Column(String(50))  # "stripe", "crypto"
    payment_id = Column(String(255))
    
    # Subscription
    subscription_active = Column(Boolean, default=True)
    subscription_expires_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    template = relationship("Template", back_populates="purchases")

