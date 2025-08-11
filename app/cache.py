import redis
class RedisCache:
    def __init__(self, url: str):
        self._conn = redis.from_url(url)
    def get(self, key: str) -> str:
        value = self._conn.get(key)
        return value.decode('utf-8') if value else None
    def set(self, key: str, value: str, ttl: int = None) -> None:
        if ttl:
            self._conn.setex(key, ttl, value)
        else:
            self._conn.set(key, value)
