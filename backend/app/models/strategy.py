"""
Strategy Models for Visual Workflow Builder
"""
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Float, Text, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum

from app.core.database import Base


class NodeType(str, enum.Enum):
    """Types of nodes in the visual workflow"""
    # Triggers
    TRIGGER_SCHEDULE = "trigger_schedule"
    TRIGGER_PRICE = "trigger_price"
    TRIGGER_VOLUME = "trigger_volume"
    TRIGGER_NEWS = "trigger_news"
    TRIGGER_SENTIMENT = "trigger_sentiment"
    TRIGGER_ONCHAIN = "trigger_onchain"
    TRIGGER_WEBHOOK = "trigger_webhook"
    
    # Data Sources
    DATA_MARKET = "data_market"
    DATA_SENTIMENT = "data_sentiment"
    DATA_NEWS = "data_news"
    DATA_ONCHAIN = "data_onchain"
    DATA_PREDICTION_MARKET = "data_prediction_market"
    DATA_TECHNICAL = "data_technical"
    
    # Analysis
    ANALYSIS_AI = "analysis_ai"
    ANALYSIS_INDICATOR = "analysis_indicator"
    ANALYSIS_PATTERN = "analysis_pattern"
    ANALYSIS_CORRELATION = "analysis_correlation"
    
    # Logic
    LOGIC_CONDITION = "logic_condition"
    LOGIC_BRANCH = "logic_branch"
    LOGIC_MERGE = "logic_merge"
    LOGIC_DELAY = "logic_delay"
    LOGIC_LOOP = "logic_loop"
    
    # Actions
    ACTION_BUY = "action_buy"
    ACTION_SELL = "action_sell"
    ACTION_LIMIT_ORDER = "action_limit_order"
    ACTION_STOP_LOSS = "action_stop_loss"
    ACTION_TAKE_PROFIT = "action_take_profit"
    ACTION_DCA = "action_dca"
    ACTION_REBALANCE = "action_rebalance"
    
    # Notifications
    NOTIFY_EMAIL = "notify_email"
    NOTIFY_DISCORD = "notify_discord"
    NOTIFY_TELEGRAM = "notify_telegram"
    NOTIFY_WEBHOOK = "notify_webhook"


class Strategy(Base):
    """Visual strategy workflow definition"""
    __tablename__ = "strategies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False, unique=True)
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    version = Column(Integer, default=1)
    
    # Canvas settings
    canvas_config = Column(JSON, default={
        "zoom": 1.0,
        "position": {"x": 0, "y": 0}
    })
    
    # Validation
    is_valid = Column(Integer, default=0)  # Boolean as int for SQLite compat
    validation_errors = Column(JSON, default=[])
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    agent = relationship("Agent", back_populates="strategy")
    nodes = relationship("StrategyNode", back_populates="strategy", cascade="all, delete-orphan")
    edges = relationship("StrategyEdge", back_populates="strategy", cascade="all, delete-orphan")


class StrategyNode(Base):
    """Node in the visual strategy workflow"""
    __tablename__ = "strategy_nodes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id = Column(UUID(as_uuid=True), ForeignKey("strategies.id"), nullable=False)
    
    # Node identification
    node_id = Column(String(100), nullable=False)  # Frontend-generated ID
    node_type = Column(Enum(NodeType), nullable=False)
    
    # Display
    label = Column(String(255))
    position_x = Column(Float, default=0)
    position_y = Column(Float, default=0)
    
    # Configuration (type-specific settings)
    config = Column(JSON, default={})
    """
    Example configs:
    
    trigger_price: {
        "asset": "BTC/USDT",
        "condition": "crosses_above",
        "value": 50000
    }
    
    data_sentiment: {
        "sources": ["twitter", "reddit"],
        "keywords": ["bitcoin", "btc"],
        "timeframe": "1h"
    }
    
    analysis_ai: {
        "model": "gpt-4",
        "prompt_template": "Analyze the following market data...",
        "temperature": 0.7
    }
    
    action_buy: {
        "exchange": "coinbase",
        "asset": "BTC/USDT",
        "amount_type": "percent",
        "amount": 10
    }
    """
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    strategy = relationship("Strategy", back_populates="nodes")


class StrategyEdge(Base):
    """Connection between nodes in the workflow"""
    __tablename__ = "strategy_edges"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id = Column(UUID(as_uuid=True), ForeignKey("strategies.id"), nullable=False)
    
    # Connection
    edge_id = Column(String(100), nullable=False)  # Frontend-generated ID
    source_node_id = Column(String(100), nullable=False)
    target_node_id = Column(String(100), nullable=False)
    source_handle = Column(String(50))  # Output handle name
    target_handle = Column(String(50))  # Input handle name
    
    # Conditional edges
    condition = Column(JSON)  # Optional condition for this edge
    label = Column(String(100))  # Edge label (e.g., "true", "false")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    strategy = relationship("Strategy", back_populates="edges")

