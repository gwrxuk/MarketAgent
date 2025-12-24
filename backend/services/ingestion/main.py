"""
Data Ingestion Service

Handles real-time data ingestion from multiple sources:
- Market data (prices, volumes, order books)
- Social sentiment (Twitter, Reddit, Discord)
- News feeds
- On-chain data (whale movements, exchange flows)
- Prediction market data
"""
import asyncio
import json
import signal
from datetime import datetime
from typing import Dict, List, Any
import structlog
import redis.asyncio as redis
import httpx
import ccxt.async_support as ccxt

from app.core.config import settings

logger = structlog.get_logger()


class MarketDataIngester:
    """Ingests market data from various exchanges"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.exchanges: Dict[str, ccxt.Exchange] = {}
        self.watching_pairs: List[str] = [
            "BTC/USDT", "ETH/USDT", "SOL/USDT", "AVAX/USDT",
            "MATIC/USDT", "LINK/USDT", "UNI/USDT", "AAVE/USDT"
        ]
    
    async def setup(self):
        """Initialize exchange connections"""
        # Coinbase
        if settings.COINBASE_API_KEY:
            self.exchanges["coinbase"] = ccxt.coinbase({
                "apiKey": settings.COINBASE_API_KEY,
                "secret": settings.COINBASE_API_SECRET,
            })
        
        # For demo, use public data from Binance
        self.exchanges["binance"] = ccxt.binance()
        
        logger.info("Market data ingester initialized", exchanges=list(self.exchanges.keys()))
    
    async def start(self):
        """Start ingesting market data"""
        while True:
            try:
                for exchange_id, exchange in self.exchanges.items():
                    for pair in self.watching_pairs:
                        await self._fetch_price(exchange_id, exchange, pair)
                
                # Fetch every 5 seconds
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error("Market data ingestion error", error=str(e))
                await asyncio.sleep(10)
    
    async def _fetch_price(self, exchange_id: str, exchange: ccxt.Exchange, pair: str):
        """Fetch and cache price for a pair"""
        try:
            ticker = await exchange.fetch_ticker(pair)
            
            data = {
                "exchange": exchange_id,
                "pair": pair,
                "price": ticker["last"],
                "bid": ticker["bid"],
                "ask": ticker["ask"],
                "volume_24h": ticker["quoteVolume"],
                "change_24h": ticker["percentage"],
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            # Cache in Redis
            await self.redis.set(
                f"price:{pair}",
                str(ticker["last"]),
                ex=60
            )
            
            await self.redis.set(
                f"ticker:{exchange_id}:{pair}",
                json.dumps(data),
                ex=60
            )
            
            # Publish price update
            await self.redis.publish(
                f"prices:{pair}",
                json.dumps(data)
            )
            
        except Exception as e:
            logger.warning("Failed to fetch price", exchange=exchange_id, pair=pair, error=str(e))
    
    async def cleanup(self):
        """Close exchange connections"""
        for exchange in self.exchanges.values():
            await exchange.close()


class SentimentIngester:
    """Ingests social sentiment data"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.keywords = ["bitcoin", "btc", "ethereum", "eth", "solana", "sol", "crypto"]
        self.http_client = None
    
    async def setup(self):
        """Initialize HTTP client"""
        self.http_client = httpx.AsyncClient(timeout=30.0)
        logger.info("Sentiment ingester initialized")
    
    async def start(self):
        """Start ingesting sentiment data"""
        while True:
            try:
                for keyword in self.keywords:
                    await self._analyze_sentiment(keyword)
                
                # Update every minute
                await asyncio.sleep(60)
                
            except Exception as e:
                logger.error("Sentiment ingestion error", error=str(e))
                await asyncio.sleep(30)
    
    async def _analyze_sentiment(self, keyword: str):
        """Analyze sentiment for a keyword"""
        try:
            # In production, this would:
            # 1. Fetch tweets from Twitter API
            # 2. Fetch posts from Reddit API
            # 3. Run sentiment analysis using NLP models
            
            # For demo, generate mock sentiment data
            import random
            
            sentiment = {
                "keyword": keyword,
                "score": random.uniform(0.3, 0.8),  # 0-1 scale
                "volume": random.randint(100, 10000),
                "trend": random.choice(["up", "down", "neutral"]),
                "sources": {
                    "twitter": random.uniform(0.3, 0.8),
                    "reddit": random.uniform(0.3, 0.8),
                },
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            await self.redis.set(
                f"sentiment:{keyword}",
                json.dumps(sentiment),
                ex=300  # 5 minute cache
            )
            
            await self.redis.publish(
                f"sentiment:{keyword}",
                json.dumps(sentiment)
            )
            
        except Exception as e:
            logger.warning("Failed to analyze sentiment", keyword=keyword, error=str(e))
    
    async def cleanup(self):
        """Close HTTP client"""
        if self.http_client:
            await self.http_client.aclose()


class NewsIngester:
    """Ingests news from various sources"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.http_client = None
    
    async def setup(self):
        """Initialize HTTP client"""
        self.http_client = httpx.AsyncClient(timeout=30.0)
        logger.info("News ingester initialized")
    
    async def start(self):
        """Start ingesting news"""
        while True:
            try:
                await self._fetch_news()
                
                # Update every 5 minutes
                await asyncio.sleep(300)
                
            except Exception as e:
                logger.error("News ingestion error", error=str(e))
                await asyncio.sleep(60)
    
    async def _fetch_news(self):
        """Fetch and analyze crypto news"""
        try:
            # In production, fetch from NewsAPI, CoinDesk, etc.
            # For demo, generate mock news
            
            news = [
                {
                    "id": "1",
                    "title": "Bitcoin ETF sees record inflows",
                    "source": "CoinDesk",
                    "sentiment": "positive",
                    "relevance_score": 0.9,
                    "timestamp": datetime.utcnow().isoformat(),
                },
                {
                    "id": "2",
                    "title": "Ethereum network upgrade scheduled",
                    "source": "The Block",
                    "sentiment": "neutral",
                    "relevance_score": 0.8,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            ]
            
            await self.redis.set(
                "news:latest",
                json.dumps(news),
                ex=600
            )
            
            await self.redis.publish("news:updates", json.dumps(news))
            
        except Exception as e:
            logger.warning("Failed to fetch news", error=str(e))
    
    async def cleanup(self):
        """Close HTTP client"""
        if self.http_client:
            await self.http_client.aclose()


class OnChainIngester:
    """Ingests on-chain data"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.http_client = None
    
    async def setup(self):
        """Initialize connections"""
        self.http_client = httpx.AsyncClient(timeout=30.0)
        logger.info("On-chain ingester initialized")
    
    async def start(self):
        """Start ingesting on-chain data"""
        while True:
            try:
                await self._fetch_whale_movements()
                await self._fetch_exchange_flows()
                
                # Update every 30 seconds
                await asyncio.sleep(30)
                
            except Exception as e:
                logger.error("On-chain ingestion error", error=str(e))
                await asyncio.sleep(30)
    
    async def _fetch_whale_movements(self):
        """Fetch large transaction data"""
        try:
            # In production, use Etherscan, Whale Alert APIs, etc.
            # For demo, generate mock data
            
            import random
            
            whale_data = {
                "chain": "ethereum",
                "large_txs_1h": random.randint(5, 50),
                "total_volume_usd": random.randint(10_000_000, 500_000_000),
                "top_movements": [
                    {
                        "from": "0x..." if random.random() > 0.5 else "exchange",
                        "to": "exchange" if random.random() > 0.5 else "0x...",
                        "amount_usd": random.randint(1_000_000, 50_000_000),
                        "token": random.choice(["ETH", "USDT", "USDC"]),
                    }
                ],
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            await self.redis.set(
                "onchain:ethereum:whale_txs",
                json.dumps(whale_data),
                ex=120
            )
            
            await self.redis.publish("onchain:whale", json.dumps(whale_data))
            
        except Exception as e:
            logger.warning("Failed to fetch whale data", error=str(e))
    
    async def _fetch_exchange_flows(self):
        """Fetch exchange inflow/outflow data"""
        try:
            import random
            
            flow_data = {
                "chain": "ethereum",
                "net_flow_usd": random.randint(-100_000_000, 100_000_000),
                "inflow_usd": random.randint(50_000_000, 200_000_000),
                "outflow_usd": random.randint(50_000_000, 200_000_000),
                "top_exchanges": {
                    "binance": random.randint(-50_000_000, 50_000_000),
                    "coinbase": random.randint(-50_000_000, 50_000_000),
                    "kraken": random.randint(-20_000_000, 20_000_000),
                },
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            await self.redis.set(
                "onchain:ethereum:exchange_flows",
                json.dumps(flow_data),
                ex=120
            )
            
            await self.redis.publish("onchain:flows", json.dumps(flow_data))
            
        except Exception as e:
            logger.warning("Failed to fetch exchange flows", error=str(e))
    
    async def cleanup(self):
        """Close HTTP client"""
        if self.http_client:
            await self.http_client.aclose()


class PredictionMarketIngester:
    """Ingests prediction market data from Polymarket, etc."""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.http_client = None
    
    async def setup(self):
        """Initialize connections"""
        self.http_client = httpx.AsyncClient(timeout=30.0)
        logger.info("Prediction market ingester initialized")
    
    async def start(self):
        """Start ingesting prediction market data"""
        while True:
            try:
                await self._fetch_polymarket_data()
                
                # Update every minute
                await asyncio.sleep(60)
                
            except Exception as e:
                logger.error("Prediction market ingestion error", error=str(e))
                await asyncio.sleep(30)
    
    async def _fetch_polymarket_data(self):
        """Fetch Polymarket data"""
        try:
            # In production, use Polymarket API
            # For demo, generate mock data
            
            import random
            
            markets = [
                {
                    "id": "btc-100k-2024",
                    "title": "Will BTC reach $100k in 2024?",
                    "yes_price": random.uniform(0.3, 0.7),
                    "no_price": 1 - random.uniform(0.3, 0.7),
                    "volume_24h": random.randint(100_000, 1_000_000),
                    "liquidity": random.randint(500_000, 5_000_000),
                },
                {
                    "id": "eth-etf-approved",
                    "title": "ETH ETF approved by end of Q2?",
                    "yes_price": random.uniform(0.4, 0.8),
                    "no_price": 1 - random.uniform(0.4, 0.8),
                    "volume_24h": random.randint(50_000, 500_000),
                    "liquidity": random.randint(200_000, 2_000_000),
                },
            ]
            
            await self.redis.set(
                "prediction:polymarket:markets",
                json.dumps(markets),
                ex=120
            )
            
            await self.redis.publish("prediction:updates", json.dumps(markets))
            
        except Exception as e:
            logger.warning("Failed to fetch prediction market data", error=str(e))
    
    async def cleanup(self):
        """Close HTTP client"""
        if self.http_client:
            await self.http_client.aclose()


class DataIngestionService:
    """Main data ingestion service"""
    
    def __init__(self):
        self.running = False
        self.redis = None
        self.ingesters = []
    
    async def setup(self):
        """Initialize all ingesters"""
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        
        # Initialize all ingesters
        self.ingesters = [
            MarketDataIngester(self.redis),
            SentimentIngester(self.redis),
            NewsIngester(self.redis),
            OnChainIngester(self.redis),
            PredictionMarketIngester(self.redis),
        ]
        
        for ingester in self.ingesters:
            await ingester.setup()
        
        logger.info("Data ingestion service initialized")
    
    async def start(self):
        """Start all ingesters"""
        await self.setup()
        self.running = True
        
        logger.info("Starting data ingestion service...")
        
        # Run all ingesters concurrently
        tasks = [
            asyncio.create_task(ingester.start())
            for ingester in self.ingesters
        ]
        
        # Add health check
        tasks.append(asyncio.create_task(self._health_check()))
        
        await asyncio.gather(*tasks)
    
    async def stop(self):
        """Stop all ingesters"""
        logger.info("Stopping data ingestion service...")
        self.running = False
        
        for ingester in self.ingesters:
            await ingester.cleanup()
        
        if self.redis:
            await self.redis.close()
    
    async def _health_check(self):
        """Periodic health check"""
        while self.running:
            try:
                await self.redis.set(
                    "ingestion:status",
                    json.dumps({
                        "status": "running",
                        "ingesters": len(self.ingesters),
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
    service = DataIngestionService()
    
    # Handle shutdown signals
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, lambda: asyncio.create_task(service.stop()))
    
    try:
        await service.start()
    except KeyboardInterrupt:
        await service.stop()


if __name__ == "__main__":
    asyncio.run(main())

