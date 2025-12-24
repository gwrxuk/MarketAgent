"""
Execution Models for Trades and Performance Tracking
"""
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, Text, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum

from app.core.database import Base


class OrderSide(str, enum.Enum):
    BUY = "buy"
    SELL = "sell"


class OrderType(str, enum.Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"
    TRAILING_STOP = "trailing_stop"


class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    OPEN = "open"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    EXPIRED = "expired"


class AssetClass(str, enum.Enum):
    CRYPTO = "crypto"
    STOCK = "stock"
    FOREX = "forex"
    PREDICTION = "prediction"
    SPORTS = "sports"


class Trade(Base):
    """Individual trade execution record"""
    __tablename__ = "trades"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    execution_id = Column(UUID(as_uuid=True), ForeignKey("agent_executions.id"))
    
    # Order details
    exchange = Column(String(100), nullable=False)
    asset_class = Column(Enum(AssetClass), default=AssetClass.CRYPTO)
    symbol = Column(String(50), nullable=False)
    side = Column(Enum(OrderSide), nullable=False)
    order_type = Column(Enum(OrderType), default=OrderType.MARKET)
    
    # Quantities
    quantity = Column(Float, nullable=False)
    filled_quantity = Column(Float, default=0)
    
    # Prices
    limit_price = Column(Float)
    stop_price = Column(Float)
    average_fill_price = Column(Float)
    
    # Status
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    
    # Exchange response
    exchange_order_id = Column(String(255))
    exchange_response = Column(JSON)
    
    # Fees
    fee_amount = Column(Float, default=0)
    fee_currency = Column(String(20))
    
    # P&L (calculated after position close)
    realized_pnl = Column(Float)
    
    # AI reasoning
    signal_confidence = Column(Float)  # 0-1 confidence from AI
    decision_reasoning = Column(Text)  # AI explanation
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    submitted_at = Column(DateTime)
    filled_at = Column(DateTime)
    
    # Relationships
    agent = relationship("Agent", back_populates="trades")


class Position(Base):
    """Current open positions"""
    __tablename__ = "positions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    
    # Position details
    exchange = Column(String(100), nullable=False)
    symbol = Column(String(50), nullable=False)
    side = Column(String(10))  # "long" or "short"
    
    # Quantities
    quantity = Column(Float, nullable=False)
    average_entry_price = Column(Float, nullable=False)
    
    # Current valuation
    current_price = Column(Float)
    market_value = Column(Float)
    unrealized_pnl = Column(Float)
    unrealized_pnl_percent = Column(Float)
    
    # Risk management
    stop_loss_price = Column(Float)
    take_profit_price = Column(Float)
    trailing_stop_percent = Column(Float)
    
    # Timestamps
    opened_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PerformanceMetric(Base):
    """Historical performance metrics for agents"""
    __tablename__ = "performance_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    
    # Time period
    period_type = Column(String(20))  # "hourly", "daily", "weekly", "monthly"
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    
    # Returns
    starting_equity = Column(Float)
    ending_equity = Column(Float)
    net_pnl = Column(Float)
    return_percent = Column(Float)
    
    # Trading stats
    total_trades = Column(Integer, default=0)
    winning_trades = Column(Integer, default=0)
    losing_trades = Column(Integer, default=0)
    win_rate = Column(Float)
    
    # Risk metrics
    sharpe_ratio = Column(Float)
    sortino_ratio = Column(Float)
    max_drawdown = Column(Float)
    max_drawdown_duration_hours = Column(Integer)
    
    # Trade quality
    average_win = Column(Float)
    average_loss = Column(Float)
    profit_factor = Column(Float)
    expectancy = Column(Float)
    
    # Volume
    total_volume = Column(Float)
    fees_paid = Column(Float)
    
    # Benchmark comparison
    benchmark_return = Column(Float)  # e.g., BTC return
    alpha = Column(Float)  # Excess return over benchmark
    
    created_at = Column(DateTime, default=datetime.utcnow)


class DailySnapshot(Base):
    """Daily portfolio snapshots for charting"""
    __tablename__ = "daily_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    
    date = Column(DateTime, nullable=False, index=True)
    
    # Portfolio value
    total_equity = Column(Float)
    cash_balance = Column(Float)
    positions_value = Column(Float)
    
    # Daily stats
    daily_pnl = Column(Float)
    daily_return_percent = Column(Float)
    
    # Cumulative
    cumulative_return_percent = Column(Float)
    high_water_mark = Column(Float)
    drawdown_percent = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)

