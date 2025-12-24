"""
Strategy Workflow Endpoints for Visual Builder
"""
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import uuid

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.agent import Agent
from app.models.strategy import Strategy, StrategyNode, StrategyEdge, NodeType

router = APIRouter()


class NodeConfig(BaseModel):
    """Configuration for a workflow node"""
    node_id: str
    node_type: NodeType
    label: str | None = None
    position_x: float = 0
    position_y: float = 0
    config: dict = {}


class EdgeConfig(BaseModel):
    """Configuration for a workflow edge"""
    edge_id: str
    source_node_id: str
    target_node_id: str
    source_handle: str | None = None
    target_handle: str | None = None
    condition: dict | None = None
    label: str | None = None


class StrategyCreate(BaseModel):
    agent_id: str
    name: str
    description: str | None = None
    nodes: List[NodeConfig] = []
    edges: List[EdgeConfig] = []


class StrategyUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    nodes: List[NodeConfig] | None = None
    edges: List[EdgeConfig] | None = None
    canvas_config: dict | None = None


class NodeResponse(BaseModel):
    id: str
    node_id: str
    node_type: str
    label: str | None
    position_x: float
    position_y: float
    config: dict


class EdgeResponse(BaseModel):
    id: str
    edge_id: str
    source_node_id: str
    target_node_id: str
    source_handle: str | None
    target_handle: str | None
    condition: dict | None
    label: str | None


class StrategyResponse(BaseModel):
    id: str
    agent_id: str
    name: str
    description: str | None
    version: int
    canvas_config: dict
    is_valid: bool
    validation_errors: List[str]
    nodes: List[NodeResponse]
    edges: List[EdgeResponse]
    created_at: datetime
    updated_at: datetime


class NodeTypeInfo(BaseModel):
    """Information about available node types"""
    type: str
    category: str
    label: str
    description: str
    inputs: List[str]
    outputs: List[str]
    config_schema: dict


@router.get("/node-types", response_model=List[NodeTypeInfo])
async def get_node_types():
    """Get all available node types for the visual builder"""
    return [
        # Triggers
        NodeTypeInfo(
            type="trigger_schedule",
            category="trigger",
            label="Schedule Trigger",
            description="Trigger agent on a schedule (cron)",
            inputs=[],
            outputs=["signal"],
            config_schema={
                "cron": {"type": "string", "required": True},
                "timezone": {"type": "string", "default": "UTC"}
            }
        ),
        NodeTypeInfo(
            type="trigger_price",
            category="trigger",
            label="Price Trigger",
            description="Trigger when price crosses a threshold",
            inputs=[],
            outputs=["signal"],
            config_schema={
                "asset": {"type": "string", "required": True},
                "condition": {"type": "enum", "values": ["crosses_above", "crosses_below"]},
                "value": {"type": "number", "required": True}
            }
        ),
        NodeTypeInfo(
            type="trigger_sentiment",
            category="trigger",
            label="Sentiment Trigger",
            description="Trigger based on social sentiment changes",
            inputs=[],
            outputs=["signal"],
            config_schema={
                "asset": {"type": "string", "required": True},
                "threshold": {"type": "number", "default": 0.7},
                "direction": {"type": "enum", "values": ["bullish", "bearish"]}
            }
        ),
        # Data Sources
        NodeTypeInfo(
            type="data_market",
            category="data",
            label="Market Data",
            description="Fetch current market data (price, volume, etc.)",
            inputs=["trigger"],
            outputs=["data"],
            config_schema={
                "assets": {"type": "array", "items": "string"},
                "exchange": {"type": "string"},
                "include_orderbook": {"type": "boolean", "default": False}
            }
        ),
        NodeTypeInfo(
            type="data_sentiment",
            category="data",
            label="Sentiment Data",
            description="Fetch social sentiment analysis",
            inputs=["trigger"],
            outputs=["data"],
            config_schema={
                "sources": {"type": "array", "values": ["twitter", "reddit", "news"]},
                "keywords": {"type": "array", "items": "string"},
                "timeframe": {"type": "string", "default": "1h"}
            }
        ),
        NodeTypeInfo(
            type="data_onchain",
            category="data",
            label="On-Chain Data",
            description="Fetch blockchain data (whale movements, etc.)",
            inputs=["trigger"],
            outputs=["data"],
            config_schema={
                "chain": {"type": "enum", "values": ["ethereum", "bitcoin", "solana"]},
                "metrics": {"type": "array", "values": ["whale_txs", "exchange_flows", "active_addresses"]}
            }
        ),
        # Analysis
        NodeTypeInfo(
            type="analysis_ai",
            category="analysis",
            label="AI Analysis",
            description="Use AI to analyze data and generate insights",
            inputs=["data"],
            outputs=["analysis"],
            config_schema={
                "model": {"type": "string", "default": "gpt-4"},
                "prompt_template": {"type": "text"},
                "temperature": {"type": "number", "default": 0.7}
            }
        ),
        NodeTypeInfo(
            type="analysis_indicator",
            category="analysis",
            label="Technical Indicator",
            description="Calculate technical indicators",
            inputs=["data"],
            outputs=["analysis"],
            config_schema={
                "indicators": {"type": "array", "values": ["rsi", "macd", "ema", "bollinger"]},
                "params": {"type": "object"}
            }
        ),
        # Logic
        NodeTypeInfo(
            type="logic_condition",
            category="logic",
            label="Condition",
            description="Branch based on a condition",
            inputs=["analysis"],
            outputs=["true", "false"],
            config_schema={
                "condition": {"type": "expression"},
                "description": {"type": "string"}
            }
        ),
        # Actions
        NodeTypeInfo(
            type="action_buy",
            category="action",
            label="Buy Order",
            description="Execute a buy order",
            inputs=["signal"],
            outputs=["result"],
            config_schema={
                "exchange": {"type": "string", "required": True},
                "asset": {"type": "string", "required": True},
                "amount_type": {"type": "enum", "values": ["fixed", "percent"]},
                "amount": {"type": "number", "required": True},
                "order_type": {"type": "enum", "values": ["market", "limit"]}
            }
        ),
        NodeTypeInfo(
            type="action_sell",
            category="action",
            label="Sell Order",
            description="Execute a sell order",
            inputs=["signal"],
            outputs=["result"],
            config_schema={
                "exchange": {"type": "string", "required": True},
                "asset": {"type": "string", "required": True},
                "amount_type": {"type": "enum", "values": ["fixed", "percent", "all"]},
                "amount": {"type": "number"},
                "order_type": {"type": "enum", "values": ["market", "limit"]}
            }
        ),
        NodeTypeInfo(
            type="action_dca",
            category="action",
            label="DCA Strategy",
            description="Dollar-cost averaging strategy",
            inputs=["signal"],
            outputs=["result"],
            config_schema={
                "exchange": {"type": "string", "required": True},
                "asset": {"type": "string", "required": True},
                "amount": {"type": "number", "required": True},
                "frequency": {"type": "enum", "values": ["hourly", "daily", "weekly"]}
            }
        ),
        # Notifications
        NodeTypeInfo(
            type="notify_discord",
            category="notify",
            label="Discord Notification",
            description="Send notification to Discord",
            inputs=["result"],
            outputs=[],
            config_schema={
                "webhook_url": {"type": "string", "required": True},
                "message_template": {"type": "text"}
            }
        ),
    ]


@router.get("/{agent_id}", response_model=StrategyResponse)
async def get_strategy(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get strategy for an agent"""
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
    
    # Get strategy with nodes and edges
    result = await db.execute(
        select(Strategy).where(Strategy.agent_id == uuid.UUID(agent_id))
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Strategy not found. Create one first."
        )
    
    # Get nodes
    result = await db.execute(
        select(StrategyNode).where(StrategyNode.strategy_id == strategy.id)
    )
    nodes = result.scalars().all()
    
    # Get edges
    result = await db.execute(
        select(StrategyEdge).where(StrategyEdge.strategy_id == strategy.id)
    )
    edges = result.scalars().all()
    
    return StrategyResponse(
        id=str(strategy.id),
        agent_id=str(strategy.agent_id),
        name=strategy.name,
        description=strategy.description,
        version=strategy.version,
        canvas_config=strategy.canvas_config or {},
        is_valid=bool(strategy.is_valid),
        validation_errors=strategy.validation_errors or [],
        nodes=[
            NodeResponse(
                id=str(n.id),
                node_id=n.node_id,
                node_type=n.node_type.value,
                label=n.label,
                position_x=n.position_x,
                position_y=n.position_y,
                config=n.config or {},
            )
            for n in nodes
        ],
        edges=[
            EdgeResponse(
                id=str(e.id),
                edge_id=e.edge_id,
                source_node_id=e.source_node_id,
                target_node_id=e.target_node_id,
                source_handle=e.source_handle,
                target_handle=e.target_handle,
                condition=e.condition,
                label=e.label,
            )
            for e in edges
        ],
        created_at=strategy.created_at,
        updated_at=strategy.updated_at,
    )


@router.post("", response_model=StrategyResponse)
async def create_strategy(
    strategy_data: StrategyCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new strategy for an agent"""
    # Verify ownership
    result = await db.execute(
        select(Agent).where(
            Agent.id == uuid.UUID(strategy_data.agent_id),
            Agent.owner_id == current_user.id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Check if strategy already exists
    result = await db.execute(
        select(Strategy).where(Strategy.agent_id == uuid.UUID(strategy_data.agent_id))
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Strategy already exists for this agent. Use update instead."
        )
    
    # Create strategy
    strategy = Strategy(
        id=uuid.uuid4(),
        agent_id=uuid.UUID(strategy_data.agent_id),
        name=strategy_data.name,
        description=strategy_data.description,
    )
    db.add(strategy)
    await db.flush()
    
    # Create nodes
    nodes = []
    for node_data in strategy_data.nodes:
        node = StrategyNode(
            id=uuid.uuid4(),
            strategy_id=strategy.id,
            node_id=node_data.node_id,
            node_type=node_data.node_type,
            label=node_data.label,
            position_x=node_data.position_x,
            position_y=node_data.position_y,
            config=node_data.config,
        )
        db.add(node)
        nodes.append(node)
    
    # Create edges
    edges = []
    for edge_data in strategy_data.edges:
        edge = StrategyEdge(
            id=uuid.uuid4(),
            strategy_id=strategy.id,
            edge_id=edge_data.edge_id,
            source_node_id=edge_data.source_node_id,
            target_node_id=edge_data.target_node_id,
            source_handle=edge_data.source_handle,
            target_handle=edge_data.target_handle,
            condition=edge_data.condition,
            label=edge_data.label,
        )
        db.add(edge)
        edges.append(edge)
    
    await db.commit()
    
    return StrategyResponse(
        id=str(strategy.id),
        agent_id=str(strategy.agent_id),
        name=strategy.name,
        description=strategy.description,
        version=strategy.version,
        canvas_config=strategy.canvas_config or {},
        is_valid=bool(strategy.is_valid),
        validation_errors=strategy.validation_errors or [],
        nodes=[
            NodeResponse(
                id=str(n.id),
                node_id=n.node_id,
                node_type=n.node_type.value,
                label=n.label,
                position_x=n.position_x,
                position_y=n.position_y,
                config=n.config or {},
            )
            for n in nodes
        ],
        edges=[
            EdgeResponse(
                id=str(e.id),
                edge_id=e.edge_id,
                source_node_id=e.source_node_id,
                target_node_id=e.target_node_id,
                source_handle=e.source_handle,
                target_handle=e.target_handle,
                condition=e.condition,
                label=e.label,
            )
            for e in edges
        ],
        created_at=strategy.created_at,
        updated_at=strategy.updated_at,
    )


@router.put("/{agent_id}", response_model=StrategyResponse)
async def update_strategy(
    agent_id: str,
    strategy_data: StrategyUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update strategy for an agent"""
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
    
    # Get strategy
    result = await db.execute(
        select(Strategy).where(Strategy.agent_id == uuid.UUID(agent_id))
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Strategy not found"
        )
    
    # Update basic fields
    if strategy_data.name:
        strategy.name = strategy_data.name
    if strategy_data.description:
        strategy.description = strategy_data.description
    if strategy_data.canvas_config:
        strategy.canvas_config = strategy_data.canvas_config
    
    strategy.version += 1
    strategy.updated_at = datetime.utcnow()
    
    # Update nodes if provided
    nodes = []
    if strategy_data.nodes is not None:
        # Delete existing nodes
        result = await db.execute(
            select(StrategyNode).where(StrategyNode.strategy_id == strategy.id)
        )
        for node in result.scalars().all():
            await db.delete(node)
        
        # Create new nodes
        for node_data in strategy_data.nodes:
            node = StrategyNode(
                id=uuid.uuid4(),
                strategy_id=strategy.id,
                node_id=node_data.node_id,
                node_type=node_data.node_type,
                label=node_data.label,
                position_x=node_data.position_x,
                position_y=node_data.position_y,
                config=node_data.config,
            )
            db.add(node)
            nodes.append(node)
    else:
        result = await db.execute(
            select(StrategyNode).where(StrategyNode.strategy_id == strategy.id)
        )
        nodes = list(result.scalars().all())
    
    # Update edges if provided
    edges = []
    if strategy_data.edges is not None:
        # Delete existing edges
        result = await db.execute(
            select(StrategyEdge).where(StrategyEdge.strategy_id == strategy.id)
        )
        for edge in result.scalars().all():
            await db.delete(edge)
        
        # Create new edges
        for edge_data in strategy_data.edges:
            edge = StrategyEdge(
                id=uuid.uuid4(),
                strategy_id=strategy.id,
                edge_id=edge_data.edge_id,
                source_node_id=edge_data.source_node_id,
                target_node_id=edge_data.target_node_id,
                source_handle=edge_data.source_handle,
                target_handle=edge_data.target_handle,
                condition=edge_data.condition,
                label=edge_data.label,
            )
            db.add(edge)
            edges.append(edge)
    else:
        result = await db.execute(
            select(StrategyEdge).where(StrategyEdge.strategy_id == strategy.id)
        )
        edges = list(result.scalars().all())
    
    await db.commit()
    
    return StrategyResponse(
        id=str(strategy.id),
        agent_id=str(strategy.agent_id),
        name=strategy.name,
        description=strategy.description,
        version=strategy.version,
        canvas_config=strategy.canvas_config or {},
        is_valid=bool(strategy.is_valid),
        validation_errors=strategy.validation_errors or [],
        nodes=[
            NodeResponse(
                id=str(n.id),
                node_id=n.node_id,
                node_type=n.node_type.value,
                label=n.label,
                position_x=n.position_x,
                position_y=n.position_y,
                config=n.config or {},
            )
            for n in nodes
        ],
        edges=[
            EdgeResponse(
                id=str(e.id),
                edge_id=e.edge_id,
                source_node_id=e.source_node_id,
                target_node_id=e.target_node_id,
                source_handle=e.source_handle,
                target_handle=e.target_handle,
                condition=e.condition,
                label=e.label,
            )
            for e in edges
        ],
        created_at=strategy.created_at,
        updated_at=strategy.updated_at,
    )


@router.post("/{agent_id}/validate")
async def validate_strategy(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Validate a strategy workflow"""
    # Get strategy
    result = await db.execute(
        select(Strategy).where(Strategy.agent_id == uuid.UUID(agent_id))
    )
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Strategy not found"
        )
    
    # Get nodes and edges
    nodes_result = await db.execute(
        select(StrategyNode).where(StrategyNode.strategy_id == strategy.id)
    )
    nodes = list(nodes_result.scalars().all())
    
    edges_result = await db.execute(
        select(StrategyEdge).where(StrategyEdge.strategy_id == strategy.id)
    )
    edges = list(edges_result.scalars().all())
    
    errors = []
    
    # Validation rules
    # 1. Must have at least one trigger
    triggers = [n for n in nodes if n.node_type.value.startswith("trigger_")]
    if not triggers:
        errors.append("Strategy must have at least one trigger node")
    
    # 2. Must have at least one action
    actions = [n for n in nodes if n.node_type.value.startswith("action_")]
    if not actions:
        errors.append("Strategy must have at least one action node")
    
    # 3. All nodes must be connected
    node_ids = {n.node_id for n in nodes}
    connected_nodes = set()
    for edge in edges:
        connected_nodes.add(edge.source_node_id)
        connected_nodes.add(edge.target_node_id)
    
    orphan_nodes = node_ids - connected_nodes
    if orphan_nodes and len(nodes) > 1:
        errors.append(f"Disconnected nodes found: {list(orphan_nodes)}")
    
    # 4. No cycles in trigger->action path (simplified check)
    # Full cycle detection would require graph traversal
    
    # Update validation status
    strategy.is_valid = 1 if not errors else 0
    strategy.validation_errors = errors
    await db.commit()
    
    return {
        "is_valid": not errors,
        "errors": errors,
        "node_count": len(nodes),
        "edge_count": len(edges)
    }

