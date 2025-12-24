"""
Agent Models
"""
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, Text, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum

from app.core.database import Base


class AgentStatus(str, enum.Enum):
    """Agent operational status"""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


class AgentType(str, enum.Enum):
    """Type of trading agent"""
    TREND_FOLLOWING = "trend_following"
    MEAN_REVERSION = "mean_reversion"
    ARBITRAGE = "arbitrage"
    SENTIMENT = "sentiment"
    DCA = "dca"
    PREDICTION_MARKET = "prediction_market"
    CUSTOM = "custom"


class Agent(Base):
    """Autonomous trading agent"""
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    template_id = Column(UUID(as_uuid=True), ForeignKey("templates.id"), nullable=True)
    
    # Basic info
    name = Column(String(255), nullable=False)
    description = Column(Text)
    agent_type = Column(Enum(AgentType), default=AgentType.CUSTOM)
    status = Column(Enum(AgentStatus), default=AgentStatus.DRAFT)
    
    # Strategy configuration (JSON workflow definition)
    workflow_config = Column(JSON, default={})
    
    # Trading configuration
    trading_pairs = Column(JSON, default=[])  # ["BTC/USDT", "ETH/USDT"]
    exchanges = Column(JSON, default=[])  # ["coinbase", "alpaca"]
    
    # Risk management
    max_position_size = Column(Float, default=1000.0)
    max_daily_loss = Column(Float, default=100.0)
    stop_loss_percent = Column(Float, default=5.0)
    take_profit_percent = Column(Float, default=10.0)
    
    # Performance tracking
    total_trades = Column(Integer, default=0)
    winning_trades = Column(Integer, default=0)
    total_pnl = Column(Float, default=0.0)
    sharpe_ratio = Column(Float)
    max_drawdown = Column(Float)
    
    # AI Configuration
    ai_model = Column(String(100), default="gpt-4-turbo-preview")
    ai_temperature = Column(Float, default=0.7)
    
    # Scheduling
    is_24_7 = Column(Boolean, default=True)
    schedule_cron = Column(String(100))  # Optional cron expression
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_executed_at = Column(DateTime)
    
    # Relationships
    owner = relationship("User", back_populates="agents")
    strategy = relationship("Strategy", back_populates="agent", uselist=False, cascade="all, delete-orphan")
    executions = relationship("AgentExecution", back_populates="agent", cascade="all, delete-orphan")
    logs = relationship("AgentLog", back_populates="agent", cascade="all, delete-orphan")
    trades = relationship("Trade", back_populates="agent", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Agent {self.name}>"


class AgentExecution(Base):
    """Record of agent execution cycles"""
    __tablename__ = "agent_executions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    
    # Execution details
    trigger = Column(String(100))  # "scheduled", "signal", "manual"
    status = Column(String(50))  # "running", "completed", "failed"
    
    # Results
    signals_generated = Column(Integer, default=0)
    trades_executed = Column(Integer, default=0)
    execution_time_ms = Column(Integer)
    error_message = Column(Text)
    
    # Data snapshot at execution
    market_data_snapshot = Column(JSON)
    decision_reasoning = Column(Text)  # AI explanation
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    # Relationships
    agent = relationship("Agent", back_populates="executions")


class AgentLog(Base):
    """Agent activity logs"""
    __tablename__ = "agent_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    
    level = Column(String(20))  # "info", "warning", "error", "debug"
    message = Column(Text, nullable=False)
    extra_data = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    agent = relationship("Agent", back_populates="logs")

