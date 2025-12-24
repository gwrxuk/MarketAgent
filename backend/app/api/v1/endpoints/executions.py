"""
Execution and Performance Tracking Endpoints
"""
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
import uuid

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.agent import Agent
from app.models.execution import Trade, Position, PerformanceMetric, DailySnapshot

router = APIRouter()


class TradeResponse(BaseModel):
    id: str
    agent_id: str
    exchange: str
    symbol: str
    side: str
    order_type: str
    quantity: float
    filled_quantity: float
    average_fill_price: float | None
    status: str
    fee_amount: float
    realized_pnl: float | None
    signal_confidence: float | None
    decision_reasoning: str | None
    created_at: datetime
    filled_at: datetime | None


class PositionResponse(BaseModel):
    id: str
    agent_id: str
    exchange: str
    symbol: str
    side: str
    quantity: float
    average_entry_price: float
    current_price: float | None
    market_value: float | None
    unrealized_pnl: float | None
    unrealized_pnl_percent: float | None
    stop_loss_price: float | None
    take_profit_price: float | None
    opened_at: datetime


class PerformanceSummary(BaseModel):
    total_pnl: float
    return_percent: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    sharpe_ratio: float | None
    max_drawdown: float | None
    profit_factor: float | None
    average_win: float | None
    average_loss: float | None


class DailySnapshotResponse(BaseModel):
    date: datetime
    total_equity: float
    daily_pnl: float
    daily_return_percent: float
    cumulative_return_percent: float


class PortfolioOverview(BaseModel):
    total_equity: float
    cash_balance: float
    positions_value: float
    daily_pnl: float
    daily_return_percent: float
    total_return_percent: float
    active_agents: int
    total_positions: int


@router.get("/trades", response_model=List[TradeResponse])
async def list_trades(
    agent_id: Optional[str] = None,
    exchange: Optional[str] = None,
    symbol: Optional[str] = None,
    side: Optional[str] = None,
    status: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List trades across all user's agents"""
    # Get user's agent IDs
    agent_result = await db.execute(
        select(Agent.id).where(Agent.owner_id == current_user.id)
    )
    user_agent_ids = [a for a in agent_result.scalars().all()]
    
    if not user_agent_ids:
        return []
    
    query = select(Trade).where(Trade.agent_id.in_(user_agent_ids))
    
    if agent_id:
        query = query.where(Trade.agent_id == uuid.UUID(agent_id))
    if exchange:
        query = query.where(Trade.exchange == exchange)
    if symbol:
        query = query.where(Trade.symbol == symbol)
    if side:
        query = query.where(Trade.side == side)
    if status:
        query = query.where(Trade.status == status)
    if from_date:
        query = query.where(Trade.created_at >= from_date)
    if to_date:
        query = query.where(Trade.created_at <= to_date)
    
    query = query.order_by(Trade.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    trades = result.scalars().all()
    
    return [
        TradeResponse(
            id=str(t.id),
            agent_id=str(t.agent_id),
            exchange=t.exchange,
            symbol=t.symbol,
            side=t.side.value,
            order_type=t.order_type.value,
            quantity=t.quantity,
            filled_quantity=t.filled_quantity,
            average_fill_price=t.average_fill_price,
            status=t.status.value,
            fee_amount=t.fee_amount,
            realized_pnl=t.realized_pnl,
            signal_confidence=t.signal_confidence,
            decision_reasoning=t.decision_reasoning,
            created_at=t.created_at,
            filled_at=t.filled_at,
        )
        for t in trades
    ]


@router.get("/positions", response_model=List[PositionResponse])
async def list_positions(
    agent_id: Optional[str] = None,
    exchange: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List current open positions"""
    # Get user's agent IDs
    agent_result = await db.execute(
        select(Agent.id).where(Agent.owner_id == current_user.id)
    )
    user_agent_ids = [a for a in agent_result.scalars().all()]
    
    if not user_agent_ids:
        return []
    
    query = select(Position).where(Position.agent_id.in_(user_agent_ids))
    
    if agent_id:
        query = query.where(Position.agent_id == uuid.UUID(agent_id))
    if exchange:
        query = query.where(Position.exchange == exchange)
    
    result = await db.execute(query)
    positions = result.scalars().all()
    
    return [
        PositionResponse(
            id=str(p.id),
            agent_id=str(p.agent_id),
            exchange=p.exchange,
            symbol=p.symbol,
            side=p.side,
            quantity=p.quantity,
            average_entry_price=p.average_entry_price,
            current_price=p.current_price,
            market_value=p.market_value,
            unrealized_pnl=p.unrealized_pnl,
            unrealized_pnl_percent=p.unrealized_pnl_percent,
            stop_loss_price=p.stop_loss_price,
            take_profit_price=p.take_profit_price,
            opened_at=p.opened_at,
        )
        for p in positions
    ]


@router.get("/performance/{agent_id}", response_model=PerformanceSummary)
async def get_agent_performance(
    agent_id: str,
    period: str = Query("30d", regex="^(7d|30d|90d|1y|all)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get performance summary for an agent"""
    # Verify ownership
    result = await db.execute(
        select(Agent).where(
            Agent.id == uuid.UUID(agent_id),
            Agent.owner_id == current_user.id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Calculate date range
    now = datetime.utcnow()
    if period == "7d":
        from_date = now - timedelta(days=7)
    elif period == "30d":
        from_date = now - timedelta(days=30)
    elif period == "90d":
        from_date = now - timedelta(days=90)
    elif period == "1y":
        from_date = now - timedelta(days=365)
    else:
        from_date = datetime(2000, 1, 1)
    
    # Get trades in period
    trades_result = await db.execute(
        select(Trade).where(
            Trade.agent_id == uuid.UUID(agent_id),
            Trade.created_at >= from_date,
            Trade.status == "filled"
        )
    )
    trades = trades_result.scalars().all()
    
    # Calculate metrics
    total_trades = len(trades)
    winning_trades = len([t for t in trades if t.realized_pnl and t.realized_pnl > 0])
    losing_trades = len([t for t in trades if t.realized_pnl and t.realized_pnl < 0])
    total_pnl = sum(t.realized_pnl or 0 for t in trades)
    
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    wins = [t.realized_pnl for t in trades if t.realized_pnl and t.realized_pnl > 0]
    losses = [abs(t.realized_pnl) for t in trades if t.realized_pnl and t.realized_pnl < 0]
    
    average_win = sum(wins) / len(wins) if wins else None
    average_loss = sum(losses) / len(losses) if losses else None
    profit_factor = (sum(wins) / sum(losses)) if losses and sum(losses) > 0 else None
    
    return PerformanceSummary(
        total_pnl=total_pnl,
        return_percent=0,  # Would need starting capital
        total_trades=total_trades,
        winning_trades=winning_trades,
        losing_trades=losing_trades,
        win_rate=win_rate,
        sharpe_ratio=agent.sharpe_ratio,
        max_drawdown=agent.max_drawdown,
        profit_factor=profit_factor,
        average_win=average_win,
        average_loss=average_loss,
    )


@router.get("/performance/{agent_id}/equity-curve", response_model=List[DailySnapshotResponse])
async def get_equity_curve(
    agent_id: str,
    period: str = Query("30d", regex="^(7d|30d|90d|1y|all)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get equity curve for charting"""
    # Verify ownership
    result = await db.execute(
        select(Agent).where(
            Agent.id == uuid.UUID(agent_id),
            Agent.owner_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Calculate date range
    now = datetime.utcnow()
    if period == "7d":
        from_date = now - timedelta(days=7)
    elif period == "30d":
        from_date = now - timedelta(days=30)
    elif period == "90d":
        from_date = now - timedelta(days=90)
    elif period == "1y":
        from_date = now - timedelta(days=365)
    else:
        from_date = datetime(2000, 1, 1)
    
    result = await db.execute(
        select(DailySnapshot)
        .where(
            DailySnapshot.agent_id == uuid.UUID(agent_id),
            DailySnapshot.date >= from_date
        )
        .order_by(DailySnapshot.date)
    )
    snapshots = result.scalars().all()
    
    return [
        DailySnapshotResponse(
            date=s.date,
            total_equity=s.total_equity,
            daily_pnl=s.daily_pnl,
            daily_return_percent=s.daily_return_percent,
            cumulative_return_percent=s.cumulative_return_percent,
        )
        for s in snapshots
    ]


@router.get("/portfolio", response_model=PortfolioOverview)
async def get_portfolio_overview(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get overall portfolio overview across all agents"""
    # Get all user's agents
    agents_result = await db.execute(
        select(Agent).where(Agent.owner_id == current_user.id)
    )
    agents = agents_result.scalars().all()
    
    if not agents:
        return PortfolioOverview(
            total_equity=0,
            cash_balance=0,
            positions_value=0,
            daily_pnl=0,
            daily_return_percent=0,
            total_return_percent=0,
            active_agents=0,
            total_positions=0,
        )
    
    agent_ids = [a.id for a in agents]
    active_agents = len([a for a in agents if a.status.value == "active"])
    
    # Get positions
    positions_result = await db.execute(
        select(Position).where(Position.agent_id.in_(agent_ids))
    )
    positions = positions_result.scalars().all()
    
    positions_value = sum(p.market_value or 0 for p in positions)
    unrealized_pnl = sum(p.unrealized_pnl or 0 for p in positions)
    
    # Get today's PnL from trades
    today = datetime.utcnow().date()
    trades_result = await db.execute(
        select(Trade).where(
            Trade.agent_id.in_(agent_ids),
            func.date(Trade.created_at) == today,
            Trade.status == "filled"
        )
    )
    today_trades = trades_result.scalars().all()
    daily_pnl = sum(t.realized_pnl or 0 for t in today_trades) + unrealized_pnl
    
    # Calculate totals
    total_pnl = sum(a.total_pnl for a in agents)
    
    return PortfolioOverview(
        total_equity=positions_value,  # Simplified - would need actual equity tracking
        cash_balance=0,  # Would need cash tracking
        positions_value=positions_value,
        daily_pnl=daily_pnl,
        daily_return_percent=0,  # Would need starting capital
        total_return_percent=0,  # Would need starting capital
        active_agents=active_agents,
        total_positions=len(positions),
    )


@router.get("/analytics/summary")
async def get_analytics_summary(
    period: str = Query("30d", regex="^(7d|30d|90d|1y)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get analytics summary for dashboard"""
    # Calculate date range
    now = datetime.utcnow()
    if period == "7d":
        from_date = now - timedelta(days=7)
    elif period == "30d":
        from_date = now - timedelta(days=30)
    elif period == "90d":
        from_date = now - timedelta(days=90)
    else:
        from_date = now - timedelta(days=365)
    
    # Get user's agents
    agents_result = await db.execute(
        select(Agent).where(Agent.owner_id == current_user.id)
    )
    agents = agents_result.scalars().all()
    
    if not agents:
        return {
            "period": period,
            "total_agents": 0,
            "active_agents": 0,
            "total_trades": 0,
            "total_pnl": 0,
            "best_agent": None,
            "worst_agent": None,
            "most_active_asset": None,
            "top_exchange": None,
        }
    
    agent_ids = [a.id for a in agents]
    
    # Get trades in period
    trades_result = await db.execute(
        select(Trade).where(
            Trade.agent_id.in_(agent_ids),
            Trade.created_at >= from_date
        )
    )
    trades = trades_result.scalars().all()
    
    # Calculate stats
    total_pnl = sum(t.realized_pnl or 0 for t in trades)
    
    # Best/worst agents by PnL
    agent_pnl = {}
    for t in trades:
        agent_pnl[str(t.agent_id)] = agent_pnl.get(str(t.agent_id), 0) + (t.realized_pnl or 0)
    
    sorted_agents = sorted(agent_pnl.items(), key=lambda x: x[1], reverse=True)
    best_agent_id = sorted_agents[0][0] if sorted_agents else None
    worst_agent_id = sorted_agents[-1][0] if sorted_agents else None
    
    best_agent = next((a for a in agents if str(a.id) == best_agent_id), None) if best_agent_id else None
    worst_agent = next((a for a in agents if str(a.id) == worst_agent_id), None) if worst_agent_id else None
    
    # Most active asset
    asset_counts = {}
    for t in trades:
        asset_counts[t.symbol] = asset_counts.get(t.symbol, 0) + 1
    most_active_asset = max(asset_counts.items(), key=lambda x: x[1])[0] if asset_counts else None
    
    # Top exchange
    exchange_counts = {}
    for t in trades:
        exchange_counts[t.exchange] = exchange_counts.get(t.exchange, 0) + 1
    top_exchange = max(exchange_counts.items(), key=lambda x: x[1])[0] if exchange_counts else None
    
    return {
        "period": period,
        "total_agents": len(agents),
        "active_agents": len([a for a in agents if a.status.value == "active"]),
        "total_trades": len(trades),
        "total_pnl": total_pnl,
        "best_agent": {"id": str(best_agent.id), "name": best_agent.name, "pnl": agent_pnl.get(str(best_agent.id), 0)} if best_agent else None,
        "worst_agent": {"id": str(worst_agent.id), "name": worst_agent.name, "pnl": agent_pnl.get(str(worst_agent.id), 0)} if worst_agent else None,
        "most_active_asset": most_active_asset,
        "top_exchange": top_exchange,
    }

