import redis

from app.config import settings

redis_client = redis.Redis.from_url(
    settings.redis_url,
    decode_responses=True
)

def invalidate_product_cache():
    for key in redis_client.scan_iter("products:*"):
        redis_client.delete(key)