"""
Agent Orchestration Service

This service manages the lifecycle of all active agents:
- Monitors agent schedules and triggers
- Coordinates workflow execution
- Manages AI decision making
- Routes execution commands
"""
import asyncio
import json
import signal
from datetime import datetime, timedelta
from typing import Dict, List, Any
import structlog
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from croniter import croniter

from app.core.config import settings
from app.models.agent import Agent, AgentStatus, AgentExecution, AgentLog
from app.models.strategy import Strategy, StrategyNode, StrategyEdge

logger = structlog.get_logger()


class WorkflowEngine:
    """Executes agent workflows based on strategy configuration"""
    
    def __init__(self, db_session: AsyncSession, redis_client: redis.Redis):
        self.db = db_session
        self.redis = redis_client
        self._node_handlers = {
            # Triggers
            "trigger_schedule": self._handle_trigger_schedule,
            "trigger_price": self._handle_trigger_price,
            "trigger_sentiment": self._handle_trigger_sentiment,
            # Data
            "data_market": self._handle_data_market,
            "data_sentiment": self._handle_data_sentiment,
            "data_onchain": self._handle_data_onchain,
            # Analysis
            "analysis_ai": self._handle_analysis_ai,
            "analysis_indicator": self._handle_analysis_indicator,
            # Logic
            "logic_condition": self._handle_logic_condition,
            # Actions
            "action_buy": self._handle_action_buy,
            "action_sell": self._handle_action_sell,
            "action_dca": self._handle_action_dca,
            # Notifications
            "notify_discord": self._handle_notify_discord,
        }
    
    async def execute_workflow(self, agent: Agent, trigger_context: dict = None) -> dict:
        """Execute the full workflow for an agent"""
        execution = AgentExecution(
            agent_id=agent.id,
            trigger=trigger_context.get("trigger_type", "manual") if trigger_context else "manual",
            status="running",
        )
        self.db.add(execution)
        await self.db.flush()
        
        try:
            # Get strategy with nodes and edges
            result = await self.db.execute(
                select(Strategy).where(Strategy.agent_id == agent.id)
            )
            strategy = result.scalar_one_or_none()
            
            if not strategy:
                raise ValueError("No strategy found for agent")
            
            # Get nodes and edges
            nodes_result = await self.db.execute(
                select(StrategyNode).where(StrategyNode.strategy_id == strategy.id)
            )
            nodes = {n.node_id: n for n in nodes_result.scalars().all()}
            
            edges_result = await self.db.execute(
                select(StrategyEdge).where(StrategyEdge.strategy_id == strategy.id)
            )
            edges = list(edges_result.scalars().all())
            
            # Build execution graph
            graph = self._build_execution_graph(nodes, edges)
            
            # Execute workflow
            context = trigger_context or {}
            context["agent"] = agent
            context["execution_id"] = str(execution.id)
            
            result = await self._execute_graph(graph, nodes, context)
            
            execution.status = "completed"
            execution.signals_generated = result.get("signals_generated", 0)
            execution.trades_executed = result.get("trades_executed", 0)
            execution.decision_reasoning = result.get("reasoning", "")
            execution.completed_at = datetime.utcnow()
            
            # Update agent
            agent.last_executed_at = datetime.utcnow()
            
            await self.db.commit()
            
            return result
            
        except Exception as e:
            execution.status = "failed"
            execution.error_message = str(e)
            execution.completed_at = datetime.utcnow()
            await self.db.commit()
            
            # Log error
            log = AgentLog(
                agent_id=agent.id,
                level="error",
                message=f"Workflow execution failed: {str(e)}",
            )
            self.db.add(log)
            await self.db.commit()
            
            logger.error("Workflow execution failed", agent_id=str(agent.id), error=str(e))
            raise
    
    def _build_execution_graph(self, nodes: Dict, edges: List) -> Dict:
        """Build a directed graph for workflow execution"""
        graph = {node_id: {"node": node, "children": []} for node_id, node in nodes.items()}
        
        for edge in edges:
            if edge.source_node_id in graph:
                graph[edge.source_node_id]["children"].append({
                    "target": edge.target_node_id,
                    "condition": edge.condition,
                    "label": edge.label,
                })
        
        return graph
    
    async def _execute_graph(self, graph: Dict, nodes: Dict, context: dict) -> dict:
        """Execute the workflow graph starting from trigger nodes"""
        results = {"signals_generated": 0, "trades_executed": 0, "reasoning": ""}
        
        # Find trigger nodes (entry points)
        trigger_nodes = [
            node_id for node_id, node in nodes.items()
            if node.node_type.value.startswith("trigger_")
        ]
        
        # Execute from each trigger
        for trigger_id in trigger_nodes:
            await self._execute_node_chain(graph, trigger_id, context, results)
        
        return results
    
    async def _execute_node_chain(self, graph: Dict, node_id: str, context: dict, results: dict):
        """Execute a node and its connected children"""
        if node_id not in graph:
            return
        
        node_data = graph[node_id]
        node = node_data["node"]
        
        # Execute this node
        handler = self._node_handlers.get(node.node_type.value)
        if handler:
            node_result = await handler(node, context)
            context[node_id] = node_result
            
            # Track results
            if node.node_type.value.startswith("action_"):
                results["trades_executed"] += 1
            if node.node_type.value == "analysis_ai":
                results["reasoning"] = node_result.get("reasoning", "")
        
        # Execute children
        for child in node_data["children"]:
            # Check condition if present
            if child.get("condition"):
                if not self._evaluate_condition(child["condition"], context):
                    continue
            
            await self._execute_node_chain(graph, child["target"], context, results)
    
    def _evaluate_condition(self, condition: dict, context: dict) -> bool:
        """Evaluate a condition against the current context"""
        # Simple condition evaluation
        # In production, this would be a proper expression evaluator
        if not condition:
            return True
        
        field = condition.get("field")
        operator = condition.get("operator")
        value = condition.get("value")
        
        if not all([field, operator]):
            return True
        
        actual_value = context.get(field)
        
        if operator == "equals":
            return actual_value == value
        elif operator == "greater_than":
            return actual_value > value
        elif operator == "less_than":
            return actual_value < value
        elif operator == "contains":
            return value in str(actual_value)
        
        return True
    
    # Node Handlers
    async def _handle_trigger_schedule(self, node: StrategyNode, context: dict) -> dict:
        """Handle schedule trigger - always returns true when executed"""
        return {"triggered": True, "timestamp": datetime.utcnow().isoformat()}
    
    async def _handle_trigger_price(self, node: StrategyNode, context: dict) -> dict:
        """Handle price trigger"""
        config = node.config or {}
        asset = config.get("asset", "BTC/USDT")
        condition = config.get("condition", "crosses_above")
        target_price = config.get("value", 0)
        
        # Get current price from Redis cache
        price_key = f"price:{asset}"
        current_price = await self.redis.get(price_key)
        current_price = float(current_price) if current_price else 0
        
        triggered = False
        if condition == "crosses_above" and current_price >= target_price:
            triggered = True
        elif condition == "crosses_below" and current_price <= target_price:
            triggered = True
        
        return {
            "triggered": triggered,
            "current_price": current_price,
            "target_price": target_price,
            "condition": condition,
        }
    
    async def _handle_trigger_sentiment(self, node: StrategyNode, context: dict) -> dict:
        """Handle sentiment trigger"""
        config = node.config or {}
        asset = config.get("asset", "BTC")
        threshold = config.get("threshold", 0.7)
        direction = config.get("direction", "bullish")
        
        # Get sentiment from Redis
        sentiment_key = f"sentiment:{asset}"
        sentiment_data = await self.redis.get(sentiment_key)
        
        if sentiment_data:
            sentiment = json.loads(sentiment_data)
            score = sentiment.get("score", 0.5)
            
            triggered = False
            if direction == "bullish" and score >= threshold:
                triggered = True
            elif direction == "bearish" and score <= (1 - threshold):
                triggered = True
            
            return {
                "triggered": triggered,
                "sentiment_score": score,
                "threshold": threshold,
            }
        
        return {"triggered": False, "sentiment_score": None}
    
    async def _handle_data_market(self, node: StrategyNode, context: dict) -> dict:
        """Fetch market data"""
        config = node.config or {}
        assets = config.get("assets", ["BTC/USDT"])
        
        market_data = {}
        for asset in assets:
            price_key = f"price:{asset}"
            price = await self.redis.get(price_key)
            market_data[asset] = {
                "price": float(price) if price else None,
                "timestamp": datetime.utcnow().isoformat(),
            }
        
        return {"market_data": market_data}
    
    async def _handle_data_sentiment(self, node: StrategyNode, context: dict) -> dict:
        """Fetch sentiment data"""
        config = node.config or {}
        keywords = config.get("keywords", [])
        
        sentiment_data = {}
        for keyword in keywords:
            sentiment_key = f"sentiment:{keyword}"
            data = await self.redis.get(sentiment_key)
            if data:
                sentiment_data[keyword] = json.loads(data)
        
        return {"sentiment_data": sentiment_data}
    
    async def _handle_data_onchain(self, node: StrategyNode, context: dict) -> dict:
        """Fetch on-chain data"""
        config = node.config or {}
        chain = config.get("chain", "ethereum")
        metrics = config.get("metrics", ["whale_txs"])
        
        onchain_data = {}
        for metric in metrics:
            data_key = f"onchain:{chain}:{metric}"
            data = await self.redis.get(data_key)
            if data:
                onchain_data[metric] = json.loads(data)
        
        return {"onchain_data": onchain_data}
    
    async def _handle_analysis_ai(self, node: StrategyNode, context: dict) -> dict:
        """AI-powered analysis"""
        from openai import OpenAI
        
        config = node.config or {}
        model = config.get("model", "gpt-4-turbo-preview")
        prompt_template = config.get("prompt_template", "Analyze the following data and provide trading recommendations:")
        temperature = config.get("temperature", 0.7)
        
        # Build context for AI
        analysis_context = {
            "market_data": context.get("market_data", {}),
            "sentiment_data": context.get("sentiment_data", {}),
            "onchain_data": context.get("onchain_data", {}),
        }
        
        try:
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a trading analysis AI. Analyze data and provide clear buy/sell/hold recommendations with reasoning."},
                    {"role": "user", "content": f"{prompt_template}\n\nData:\n{json.dumps(analysis_context, indent=2)}"}
                ],
                temperature=temperature,
            )
            
            analysis = response.choices[0].message.content
            
            # Parse recommendation
            recommendation = "hold"
            if "buy" in analysis.lower():
                recommendation = "buy"
            elif "sell" in analysis.lower():
                recommendation = "sell"
            
            return {
                "recommendation": recommendation,
                "reasoning": analysis,
                "confidence": 0.7,  # Would need more sophisticated confidence scoring
            }
            
        except Exception as e:
            logger.error("AI analysis failed", error=str(e))
            return {"recommendation": "hold", "reasoning": f"Analysis failed: {str(e)}", "confidence": 0}
    
    async def _handle_analysis_indicator(self, node: StrategyNode, context: dict) -> dict:
        """Technical indicator analysis"""
        config = node.config or {}
        indicators = config.get("indicators", ["rsi"])
        
        # In production, this would calculate actual indicators
        # For now, return mock data
        return {
            "indicators": {
                "rsi": 45,
                "macd": {"value": 0.5, "signal": 0.3, "histogram": 0.2},
                "ema_20": 50000,
                "ema_50": 48000,
            }
        }
    
    async def _handle_logic_condition(self, node: StrategyNode, context: dict) -> dict:
        """Evaluate a condition"""
        config = node.config or {}
        condition = config.get("condition", {})
        
        result = self._evaluate_condition(condition, context)
        return {"result": result}
    
    async def _handle_action_buy(self, node: StrategyNode, context: dict) -> dict:
        """Execute buy order"""
        config = node.config or {}
        exchange = config.get("exchange", "coinbase")
        asset = config.get("asset", "BTC/USDT")
        amount = config.get("amount", 100)
        
        # Publish to execution engine
        order = {
            "action": "buy",
            "exchange": exchange,
            "asset": asset,
            "amount": amount,
            "agent_id": str(context["agent"].id),
            "execution_id": context["execution_id"],
        }
        
        await self.redis.publish("execution:orders", json.dumps(order))
        
        return {"order_submitted": True, "order": order}
    
    async def _handle_action_sell(self, node: StrategyNode, context: dict) -> dict:
        """Execute sell order"""
        config = node.config or {}
        exchange = config.get("exchange", "coinbase")
        asset = config.get("asset", "BTC/USDT")
        amount = config.get("amount", 100)
        
        order = {
            "action": "sell",
            "exchange": exchange,
            "asset": asset,
            "amount": amount,
            "agent_id": str(context["agent"].id),
            "execution_id": context["execution_id"],
        }
        
        await self.redis.publish("execution:orders", json.dumps(order))
        
        return {"order_submitted": True, "order": order}
    
    async def _handle_action_dca(self, node: StrategyNode, context: dict) -> dict:
        """Execute DCA order"""
        config = node.config or {}
        exchange = config.get("exchange", "coinbase")
        asset = config.get("asset", "BTC/USDT")
        amount = config.get("amount", 100)
        
        order = {
            "action": "dca_buy",
            "exchange": exchange,
            "asset": asset,
            "amount": amount,
            "agent_id": str(context["agent"].id),
            "execution_id": context["execution_id"],
        }
        
        await self.redis.publish("execution:orders", json.dumps(order))
        
        return {"order_submitted": True, "order": order}
    
    async def _handle_notify_discord(self, node: StrategyNode, context: dict) -> dict:
        """Send Discord notification"""
        config = node.config or {}
        webhook_url = config.get("webhook_url")
        message_template = config.get("message_template", "Agent notification")
        
        if webhook_url:
            import httpx
            async with httpx.AsyncClient() as client:
                await client.post(webhook_url, json={
                    "content": message_template,
                    "embeds": [{
                        "title": "MarketAgent Alert",
                        "description": f"Agent: {context['agent'].name}",
                        "color": 5814783,
                    }]
                })
        
        return {"notification_sent": True}


class AgentOrchestrator:
    """Main orchestrator for managing agent lifecycles"""
    
    def __init__(self):
        self.running = False
        self.active_agents: Dict[str, dict] = {}
        self.engine = None
        self.redis = None
        self.db_session_factory = None
    
    async def setup(self):
        """Initialize connections"""
        # Database
        engine = create_async_engine(
            settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
            pool_pre_ping=True,
        )
        self.db_session_factory = async_sessionmaker(engine, class_=AsyncSession)
        
        # Redis
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        
        logger.info("Orchestrator initialized")
    
    async def start(self):
        """Start the orchestrator"""
        await self.setup()
        self.running = True
        
        logger.info("Starting agent orchestrator...")
        
        # Start background tasks
        await asyncio.gather(
            self._schedule_loop(),
            self._command_listener(),
            self._health_check_loop(),
        )
    
    async def stop(self):
        """Stop the orchestrator"""
        logger.info("Stopping orchestrator...")
        self.running = False
        
        if self.redis:
            await self.redis.close()
    
    async def _schedule_loop(self):
        """Main loop for checking agent schedules"""
        while self.running:
            try:
                async with self.db_session_factory() as session:
                    # Get all active agents
                    result = await session.execute(
                        select(Agent).where(Agent.status == AgentStatus.ACTIVE)
                    )
                    agents = result.scalars().all()
                    
                    for agent in agents:
                        should_execute = await self._check_schedule(agent)
                        if should_execute:
                            await self._execute_agent(agent, session)
                
                await asyncio.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                logger.error("Schedule loop error", error=str(e))
                await asyncio.sleep(5)
    
    async def _check_schedule(self, agent: Agent) -> bool:
        """Check if agent should execute based on schedule"""
        if agent.is_24_7:
            # For 24/7 agents, execute based on last execution time
            if not agent.last_executed_at:
                return True
            
            # Default: execute every minute for active agents
            time_since_last = datetime.utcnow() - agent.last_executed_at
            return time_since_last > timedelta(minutes=1)
        
        elif agent.schedule_cron:
            # Use cron schedule
            cron = croniter(agent.schedule_cron, agent.last_executed_at or datetime.utcnow())
            next_run = cron.get_next(datetime)
            return datetime.utcnow() >= next_run
        
        return False
    
    async def _execute_agent(self, agent: Agent, session: AsyncSession):
        """Execute an agent's workflow"""
        logger.info("Executing agent", agent_id=str(agent.id), agent_name=agent.name)
        
        try:
            engine = WorkflowEngine(session, self.redis)
            result = await engine.execute_workflow(agent, {"trigger_type": "scheduled"})
            
            logger.info(
                "Agent execution completed",
                agent_id=str(agent.id),
                trades=result.get("trades_executed", 0)
            )
            
        except Exception as e:
            logger.error("Agent execution failed", agent_id=str(agent.id), error=str(e))
    
    async def _command_listener(self):
        """Listen for agent commands from API"""
        pubsub = self.redis.pubsub()
        await pubsub.subscribe("agent:commands")
        
        while self.running:
            try:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1)
                if message:
                    data = json.loads(message["data"])
                    action = data.get("action")
                    agent_id = data.get("agent_id")
                    
                    if action == "start":
                        logger.info("Starting agent", agent_id=agent_id)
                    elif action == "stop":
                        logger.info("Stopping agent", agent_id=agent_id)
                    elif action == "execute":
                        async with self.db_session_factory() as session:
                            result = await session.execute(
                                select(Agent).where(Agent.id == agent_id)
                            )
                            agent = result.scalar_one_or_none()
                            if agent:
                                await self._execute_agent(agent, session)
                
            except Exception as e:
                logger.error("Command listener error", error=str(e))
                await asyncio.sleep(1)
    
    async def _health_check_loop(self):
        """Periodic health check and status updates"""
        while self.running:
            try:
                # Update orchestrator status in Redis
                await self.redis.set(
                    "orchestrator:status",
                    json.dumps({
                        "status": "running",
                        "last_check": datetime.utcnow().isoformat(),
                    }),
                    ex=60
                )
                
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error("Health check error", error=str(e))
                await asyncio.sleep(5)


async def main():
    """Main entry point"""
    orchestrator = AgentOrchestrator()
    
    # Handle shutdown signals
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, lambda: asyncio.create_task(orchestrator.stop()))
    
    try:
        await orchestrator.start()
    except KeyboardInterrupt:
        await orchestrator.stop()


if __name__ == "__main__":
    asyncio.run(main())

