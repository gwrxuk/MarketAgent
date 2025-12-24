"""
Redis Client Configuration
"""
import redis.asyncio as redis
from app.core.config import settings


class RedisClient:
    """Async Redis client wrapper"""
    
    def __init__(self):
        self._client: redis.Redis | None = None
    
    async def connect(self):
        """Connect to Redis"""
        self._client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self._client:
            await self._client.close()
    
    @property
    def client(self) -> redis.Redis:
        if not self._client:
            raise RuntimeError("Redis client not connected")
        return self._client
    
    async def get(self, key: str) -> str | None:
        return await self.client.get(key)
    
    async def set(self, key: str, value: str, expire: int | None = None):
        await self.client.set(key, value, ex=expire)
    
    async def delete(self, key: str):
        await self.client.delete(key)
    
    async def publish(self, channel: str, message: str):
        await self.client.publish(channel, message)
    
    async def lpush(self, key: str, *values):
        await self.client.lpush(key, *values)
    
    async def lrange(self, key: str, start: int, end: int):
        return await self.client.lrange(key, start, end)


redis_client = RedisClient()

