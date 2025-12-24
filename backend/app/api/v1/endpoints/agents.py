"""
Agent Management Endpoints
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
import uuid

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.redis import redis_client
from app.models.user import User
from app.models.agent import Agent, AgentStatus, AgentType, AgentExecution, AgentLog

router = APIRouter()


class AgentCreate(BaseModel):
    name: str
    description: str | None = None
    agent_type: AgentType = AgentType.CUSTOM
    trading_pairs: List[str] = []
    exchanges: List[str] = []
    max_position_size: float = 1000.0
    max_daily_loss: float = 100.0
    stop_loss_percent: float = 5.0
    take_profit_percent: float = 10.0
    template_id: str | None = None


class AgentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    trading_pairs: List[str] | None = None
    exchanges: List[str] | None = None
    max_position_size: float | None = None
    max_daily_loss: float | None = None
    stop_loss_percent: float | None = None
    take_profit_percent: float | None = None
    workflow_config: dict | None = None
    is_24_7: bool | None = None
    schedule_cron: str | None = None


class AgentResponse(BaseModel):
    id: str
    name: str
    description: str | None
    agent_type: str
    status: str
    trading_pairs: List[str]
    exchanges: List[str]
    max_position_size: float
    total_trades: int
    total_pnl: float
    sharpe_ratio: float | None
    created_at: datetime
    last_executed_at: datetime | None

    class Config:
        from_attributes = True


class AgentDetailResponse(AgentResponse):
    workflow_config: dict
    max_daily_loss: float
    stop_loss_percent: float
    take_profit_percent: float
    winning_trades: int
    max_drawdown: float | None
    ai_model: str
    is_24_7: bool
    schedule_cron: str | None


class AgentLogResponse(BaseModel):
    id: str
    level: str
    message: str
    extra_data: dict | None
    created_at: datetime


@router.get("", response_model=List[AgentResponse])
async def list_agents(
    status: Optional[AgentStatus] = None,
    agent_type: Optional[AgentType] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all agents for current user"""
    query = select(Agent).where(Agent.owner_id == current_user.id)
    
    if status:
        query = query.where(Agent.status == status)
    if agent_type:
        query = query.where(Agent.agent_type == agent_type)
    
    query = query.order_by(Agent.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    agents = result.scalars().all()
    
    return [
        AgentResponse(
            id=str(a.id),
            name=a.name,
            description=a.description,
            agent_type=a.agent_type.value,
            status=a.status.value,
            trading_pairs=a.trading_pairs or [],
            exchanges=a.exchanges or [],
            max_position_size=a.max_position_size,
            total_trades=a.total_trades,
            total_pnl=a.total_pnl,
            sharpe_ratio=a.sharpe_ratio,
            created_at=a.created_at,
            last_executed_at=a.last_executed_at,
        )
        for a in agents
    ]


@router.post("", response_model=AgentDetailResponse)
async def create_agent(
    agent_data: AgentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new trading agent"""
    agent = Agent(
        id=uuid.uuid4(),
        owner_id=current_user.id,
        name=agent_data.name,
        description=agent_data.description,
        agent_type=agent_data.agent_type,
        trading_pairs=agent_data.trading_pairs,
        exchanges=agent_data.exchanges,
        max_position_size=agent_data.max_position_size,
        max_daily_loss=agent_data.max_daily_loss,
        stop_loss_percent=agent_data.stop_loss_percent,
        take_profit_percent=agent_data.take_profit_percent,
        template_id=uuid.UUID(agent_data.template_id) if agent_data.template_id else None,
    )
    
    db.add(agent)
    
    # Update user stats
    current_user.total_agents_created += 1
    
    await db.commit()
    await db.refresh(agent)
    
    return AgentDetailResponse(
        id=str(agent.id),
        name=agent.name,
        description=agent.description,
        agent_type=agent.agent_type.value,
        status=agent.status.value,
        trading_pairs=agent.trading_pairs or [],
        exchanges=agent.exchanges or [],
        max_position_size=agent.max_position_size,
        total_trades=agent.total_trades,
        total_pnl=agent.total_pnl,
        sharpe_ratio=agent.sharpe_ratio,
        created_at=agent.created_at,
        last_executed_at=agent.last_executed_at,
        workflow_config=agent.workflow_config or {},
        max_daily_loss=agent.max_daily_loss,
        stop_loss_percent=agent.stop_loss_percent,
        take_profit_percent=agent.take_profit_percent,
        winning_trades=agent.winning_trades,
        max_drawdown=agent.max_drawdown,
        ai_model=agent.ai_model,
        is_24_7=agent.is_24_7,
        schedule_cron=agent.schedule_cron,
    )


@router.get("/{agent_id}", response_model=AgentDetailResponse)
async def get_agent(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get agent details"""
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
    
    return AgentDetailResponse(
        id=str(agent.id),
        name=agent.name,
        description=agent.description,
        agent_type=agent.agent_type.value,
        status=agent.status.value,
        trading_pairs=agent.trading_pairs or [],
        exchanges=agent.exchanges or [],
        max_position_size=agent.max_position_size,
        total_trades=agent.total_trades,
        total_pnl=agent.total_pnl,
        sharpe_ratio=agent.sharpe_ratio,
        created_at=agent.created_at,
        last_executed_at=agent.last_executed_at,
        workflow_config=agent.workflow_config or {},
        max_daily_loss=agent.max_daily_loss,
        stop_loss_percent=agent.stop_loss_percent,
        take_profit_percent=agent.take_profit_percent,
        winning_trades=agent.winning_trades,
        max_drawdown=agent.max_drawdown,
        ai_model=agent.ai_model,
        is_24_7=agent.is_24_7,
        schedule_cron=agent.schedule_cron,
    )


@router.patch("/{agent_id}", response_model=AgentDetailResponse)
async def update_agent(
    agent_id: str,
    agent_data: AgentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update agent configuration"""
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
    
    # Update fields
    update_data = agent_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)
    
    agent.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(agent)
    
    return AgentDetailResponse(
        id=str(agent.id),
        name=agent.name,
        description=agent.description,
        agent_type=agent.agent_type.value,
        status=agent.status.value,
        trading_pairs=agent.trading_pairs or [],
        exchanges=agent.exchanges or [],
        max_position_size=agent.max_position_size,
        total_trades=agent.total_trades,
        total_pnl=agent.total_pnl,
        sharpe_ratio=agent.sharpe_ratio,
        created_at=agent.created_at,
        last_executed_at=agent.last_executed_at,
        workflow_config=agent.workflow_config or {},
        max_daily_loss=agent.max_daily_loss,
        stop_loss_percent=agent.stop_loss_percent,
        take_profit_percent=agent.take_profit_percent,
        winning_trades=agent.winning_trades,
        max_drawdown=agent.max_drawdown,
        ai_model=agent.ai_model,
        is_24_7=agent.is_24_7,
        schedule_cron=agent.schedule_cron,
    )


@router.delete("/{agent_id}")
async def delete_agent(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete an agent"""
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
    
    if agent.status == AgentStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete active agent. Stop it first."
        )
    
    await db.delete(agent)
    await db.commit()
    
    return {"message": "Agent deleted successfully"}


@router.post("/{agent_id}/start")
async def start_agent(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Start an agent"""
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
    
    if agent.status == AgentStatus.ACTIVE:
        return {"message": "Agent is already running", "status": "active"}
    
    agent.status = AgentStatus.ACTIVE
    await db.commit()
    
    # Publish to orchestrator
    await redis_client.publish(
        "agent:commands",
        f'{{"action": "start", "agent_id": "{agent_id}"}}'
    )
    
    return {"message": "Agent started", "status": "active"}


@router.post("/{agent_id}/stop")
async def stop_agent(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Stop an agent"""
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
    
    agent.status = AgentStatus.STOPPED
    await db.commit()
    
    # Publish to orchestrator
    await redis_client.publish(
        "agent:commands",
        f'{{"action": "stop", "agent_id": "{agent_id}"}}'
    )
    
    return {"message": "Agent stopped", "status": "stopped"}


@router.get("/{agent_id}/logs", response_model=List[AgentLogResponse])
async def get_agent_logs(
    agent_id: str,
    level: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get agent activity logs"""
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
    
    query = select(AgentLog).where(AgentLog.agent_id == uuid.UUID(agent_id))
    
    if level:
        query = query.where(AgentLog.level == level)
    
    query = query.order_by(AgentLog.created_at.desc()).limit(limit)
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    return [
        AgentLogResponse(
            id=str(log.id),
            level=log.level,
            message=log.message,
            extra_data=log.extra_data,
            created_at=log.created_at,
        )
        for log in logs
    ]

