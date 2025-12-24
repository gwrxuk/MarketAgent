"""
Execution Engine Service

Handles trade execution across multiple exchanges and platforms:
- Coinbase (crypto)
- Alpaca (stocks)
- Hyperliquid (perpetuals)
- Polymarket (prediction markets)
"""
import asyncio
import json
import signal
from datetime import datetime
from typing import Dict, Any, Optional
import uuid
import structlog
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
import ccxt.async_support as ccxt

from app.core.config import settings
from app.models.agent import Agent
from app.models.execution import Trade, Position, OrderSide, OrderType, OrderStatus, AssetClass

logger = structlog.get_logger()


class ExchangeConnector:
    """Base class for exchange connectors"""
    
    def __init__(self, exchange_id: str, redis_client: redis.Redis):
        self.exchange_id = exchange_id
        self.redis = redis_client
        self.connected = False
    
    async def connect(self):
        raise NotImplementedError
    
    async def disconnect(self):
        raise NotImplementedError
    
    async def execute_order(self, order: dict) -> dict:
        raise NotImplementedError
    
    async def get_balance(self) -> dict:
        raise NotImplementedError
    
    async def get_positions(self) -> list:
        raise NotImplementedError


class CoinbaseConnector(ExchangeConnector):
    """Coinbase exchange connector"""
    
    def __init__(self, redis_client: redis.Redis):
        super().__init__("coinbase", redis_client)
        self.exchange = None
    
    async def connect(self):
        if settings.COINBASE_API_KEY:
            self.exchange = ccxt.coinbase({
                "apiKey": settings.COINBASE_API_KEY,
                "secret": settings.COINBASE_API_SECRET,
                "enableRateLimit": True,
            })
            self.connected = True
            logger.info("Connected to Coinbase")
        else:
            # Demo mode
            self.exchange = ccxt.coinbase()
            self.connected = True
            logger.info("Connected to Coinbase (demo mode)")
    
    async def disconnect(self):
        if self.exchange:
            await self.exchange.close()
            self.connected = False
    
    async def execute_order(self, order: dict) -> dict:
        """Execute order on Coinbase"""
        try:
            symbol = order["asset"]
            side = order["action"]  # buy or sell
            amount = order["amount"]
            order_type = order.get("order_type", "market")
            
            if not settings.COINBASE_API_KEY:
                # Demo mode - simulate order
                return await self._simulate_order(order)
            
            if order_type == "market":
                result = await self.exchange.create_market_order(
                    symbol=symbol,
                    side=side,
                    amount=amount,
                )
            else:
                price = order.get("price")
                result = await self.exchange.create_limit_order(
                    symbol=symbol,
                    side=side,
                    amount=amount,
                    price=price,
                )
            
            return {
                "success": True,
                "exchange_order_id": result["id"],
                "status": result["status"],
                "filled_quantity": result["filled"],
                "average_price": result["average"],
                "fee": result.get("fee", {}).get("cost", 0),
                "raw_response": result,
            }
            
        except Exception as e:
            logger.error("Coinbase order failed", error=str(e))
            return {"success": False, "error": str(e)}
    
    async def _simulate_order(self, order: dict) -> dict:
        """Simulate order for demo mode"""
        # Get current price from cache
        price_key = f"price:{order['asset']}"
        price = await self.redis.get(price_key)
        price = float(price) if price else 50000  # Default BTC price
        
        return {
            "success": True,
            "exchange_order_id": f"sim_{uuid.uuid4().hex[:16]}",
            "status": "filled",
            "filled_quantity": order["amount"],
            "average_price": price,
            "fee": order["amount"] * price * 0.001,  # 0.1% fee
            "simulated": True,
        }
    
    async def get_balance(self) -> dict:
        if not settings.COINBASE_API_KEY:
            return {"USD": 10000, "BTC": 1.0, "ETH": 10.0}  # Demo balances
        
        balance = await self.exchange.fetch_balance()
        return balance["total"]
    
    async def get_positions(self) -> list:
        balance = await self.get_balance()
        return [
            {"symbol": symbol, "quantity": amount}
            for symbol, amount in balance.items()
            if amount > 0 and symbol not in ["USD", "USDT", "USDC"]
        ]


class AlpacaConnector(ExchangeConnector):
    """Alpaca (stocks) connector"""
    
    def __init__(self, redis_client: redis.Redis):
        super().__init__("alpaca", redis_client)
        self.api = None
    
    async def connect(self):
        try:
            if settings.ALPACA_API_KEY:
                import alpaca_trade_api as tradeapi
                self.api = tradeapi.REST(
                    settings.ALPACA_API_KEY,
                    settings.ALPACA_API_SECRET,
                    base_url="https://paper-api.alpaca.markets"  # Paper trading
                )
                self.connected = True
                logger.info("Connected to Alpaca")
            else:
                self.connected = True  # Demo mode
                logger.info("Connected to Alpaca (demo mode)")
        except Exception as e:
            logger.error("Failed to connect to Alpaca", error=str(e))
    
    async def disconnect(self):
        self.connected = False
    
    async def execute_order(self, order: dict) -> dict:
        """Execute order on Alpaca"""
        try:
            symbol = order["asset"].replace("/", "")  # Remove slash
            side = order["action"]
            qty = order["amount"]
            
            if not settings.ALPACA_API_KEY:
                return await self._simulate_order(order)
            
            result = self.api.submit_order(
                symbol=symbol,
                qty=qty,
                side=side,
                type="market",
                time_in_force="day"
            )
            
            return {
                "success": True,
                "exchange_order_id": result.id,
                "status": result.status,
                "filled_quantity": float(result.filled_qty or 0),
                "average_price": float(result.filled_avg_price or 0),
            }
            
        except Exception as e:
            logger.error("Alpaca order failed", error=str(e))
            return {"success": False, "error": str(e)}
    
    async def _simulate_order(self, order: dict) -> dict:
        return {
            "success": True,
            "exchange_order_id": f"sim_{uuid.uuid4().hex[:16]}",
            "status": "filled",
            "filled_quantity": order["amount"],
            "average_price": 150.0,  # Simulated price
            "simulated": True,
        }
    
    async def get_balance(self) -> dict:
        if not settings.ALPACA_API_KEY:
            return {"cash": 10000, "portfolio_value": 15000}
        
        account = self.api.get_account()
        return {
            "cash": float(account.cash),
            "portfolio_value": float(account.portfolio_value),
        }
    
    async def get_positions(self) -> list:
        if not settings.ALPACA_API_KEY:
            return [{"symbol": "AAPL", "quantity": 10}]
        
        positions = self.api.list_positions()
        return [
            {"symbol": p.symbol, "quantity": float(p.qty)}
            for p in positions
        ]


class HyperliquidConnector(ExchangeConnector):
    """Hyperliquid (perpetuals) connector"""
    
    def __init__(self, redis_client: redis.Redis):
        super().__init__("hyperliquid", redis_client)
    
    async def connect(self):
        # Hyperliquid integration would go here
        self.connected = True
        logger.info("Connected to Hyperliquid (demo mode)")
    
    async def disconnect(self):
        self.connected = False
    
    async def execute_order(self, order: dict) -> dict:
        """Execute perpetual order on Hyperliquid"""
        # Demo implementation
        return {
            "success": True,
            "exchange_order_id": f"hl_{uuid.uuid4().hex[:16]}",
            "status": "filled",
            "filled_quantity": order["amount"],
            "average_price": 50000.0,
            "simulated": True,
        }
    
    async def get_balance(self) -> dict:
        return {"USDC": 10000}
    
    async def get_positions(self) -> list:
        return []


class PolymarketConnector(ExchangeConnector):
    """Polymarket connector for prediction markets"""
    
    def __init__(self, redis_client: redis.Redis):
        super().__init__("polymarket", redis_client)
    
    async def connect(self):
        self.connected = True
        logger.info("Connected to Polymarket (demo mode)")
    
    async def disconnect(self):
        self.connected = False
    
    async def execute_order(self, order: dict) -> dict:
        """Execute prediction market order"""
        return {
            "success": True,
            "exchange_order_id": f"pm_{uuid.uuid4().hex[:16]}",
            "status": "filled",
            "filled_quantity": order["amount"],
            "average_price": order.get("price", 0.5),
            "simulated": True,
        }
    
    async def get_balance(self) -> dict:
        return {"USDC": 5000}
    
    async def get_positions(self) -> list:
        return []


class ExecutionEngine:
    """Main execution engine"""
    
    def __init__(self):
        self.running = False
        self.redis = None
        self.db_session_factory = None
        self.connectors: Dict[str, ExchangeConnector] = {}
    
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
        
        # Initialize connectors
        self.connectors = {
            "coinbase": CoinbaseConnector(self.redis),
            "alpaca": AlpacaConnector(self.redis),
            "hyperliquid": HyperliquidConnector(self.redis),
            "polymarket": PolymarketConnector(self.redis),
        }
        
        for connector in self.connectors.values():
            await connector.connect()
        
        logger.info("Execution engine initialized")
    
    async def start(self):
        """Start the execution engine"""
        await self.setup()
        self.running = True
        
        logger.info("Starting execution engine...")
        
        await asyncio.gather(
            self._order_listener(),
            self._position_monitor(),
            self._health_check(),
        )
    
    async def stop(self):
        """Stop the execution engine"""
        logger.info("Stopping execution engine...")
        self.running = False
        
        for connector in self.connectors.values():
            await connector.disconnect()
        
        if self.redis:
            await self.redis.close()
    
    async def _order_listener(self):
        """Listen for order requests from orchestrator"""
        pubsub = self.redis.pubsub()
        await pubsub.subscribe("execution:orders")
        
        while self.running:
            try:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1)
                if message:
                    order = json.loads(message["data"])
                    await self._process_order(order)
                
            except Exception as e:
                logger.error("Order listener error", error=str(e))
                await asyncio.sleep(1)
    
    async def _process_order(self, order: dict):
        """Process an incoming order"""
        logger.info("Processing order", order=order)
        
        exchange = order.get("exchange", "coinbase")
        connector = self.connectors.get(exchange)
        
        if not connector or not connector.connected:
            logger.error("Exchange not connected", exchange=exchange)
            return
        
        async with self.db_session_factory() as session:
            # Create trade record
            trade = Trade(
                id=uuid.uuid4(),
                agent_id=uuid.UUID(order["agent_id"]),
                exchange=exchange,
                symbol=order["asset"],
                side=OrderSide.BUY if order["action"] in ["buy", "dca_buy"] else OrderSide.SELL,
                order_type=OrderType.MARKET,
                quantity=order["amount"],
                status=OrderStatus.PENDING,
            )
            session.add(trade)
            await session.flush()
            
            # Execute order
            result = await connector.execute_order(order)
            
            if result["success"]:
                trade.status = OrderStatus.FILLED
                trade.exchange_order_id = result["exchange_order_id"]
                trade.filled_quantity = result.get("filled_quantity", order["amount"])
                trade.average_fill_price = result.get("average_price")
                trade.fee_amount = result.get("fee", 0)
                trade.filled_at = datetime.utcnow()
                trade.exchange_response = result
                
                # Update agent stats
                agent_result = await session.execute(
                    select(Agent).where(Agent.id == uuid.UUID(order["agent_id"]))
                )
                agent = agent_result.scalar_one_or_none()
                if agent:
                    agent.total_trades += 1
                
                logger.info("Order executed successfully", trade_id=str(trade.id))
            else:
                trade.status = OrderStatus.REJECTED
                trade.exchange_response = result
                logger.error("Order failed", trade_id=str(trade.id), error=result.get("error"))
            
            await session.commit()
            
            # Publish result
            await self.redis.publish(
                f"execution:results:{order['agent_id']}",
                json.dumps({
                    "trade_id": str(trade.id),
                    "success": result["success"],
                    "order": order,
                    "result": result,
                })
            )
    
    async def _position_monitor(self):
        """Monitor and update positions"""
        while self.running:
            try:
                async with self.db_session_factory() as session:
                    # Get all positions
                    result = await session.execute(select(Position))
                    positions = result.scalars().all()
                    
                    for position in positions:
                        # Get current price
                        price_key = f"price:{position.symbol}"
                        current_price = await self.redis.get(price_key)
                        
                        if current_price:
                            current_price = float(current_price)
                            position.current_price = current_price
                            position.market_value = position.quantity * current_price
                            
                            # Calculate unrealized P&L
                            if position.side == "long":
                                position.unrealized_pnl = (current_price - position.average_entry_price) * position.quantity
                            else:
                                position.unrealized_pnl = (position.average_entry_price - current_price) * position.quantity
                            
                            if position.average_entry_price > 0:
                                position.unrealized_pnl_percent = (position.unrealized_pnl / (position.average_entry_price * position.quantity)) * 100
                    
                    await session.commit()
                
                await asyncio.sleep(10)
                
            except Exception as e:
                logger.error("Position monitor error", error=str(e))
                await asyncio.sleep(5)
    
    async def _health_check(self):
        """Periodic health check"""
        while self.running:
            try:
                connected_exchanges = [
                    ex_id for ex_id, connector in self.connectors.items()
                    if connector.connected
                ]
                
                await self.redis.set(
                    "execution:status",
                    json.dumps({
                        "status": "running",
                        "connected_exchanges": connected_exchanges,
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
    engine = ExecutionEngine()
    
    # Handle shutdown signals
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, lambda: asyncio.create_task(engine.stop()))
    
    try:
        await engine.start()
    except KeyboardInterrupt:
        await engine.stop()


if __name__ == "__main__":
    asyncio.run(main())

