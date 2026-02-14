"""Cache layer for weather data with TTL support."""

import time
from typing import Any, Optional


class WeatherCache:
    """Simple in-memory cache with time-to-live (TTL) support.
    
    This cache stores weather data temporarily to minimize API calls.
    Cached entries automatically expire after the configured TTL period.
    """
    
    def __init__(self, ttl: int = 600):
        """Initialize the cache with a TTL.
        
        Args:
            ttl: Time-to-live in seconds (default: 600 seconds = 10 minutes)
        """
        self.ttl = ttl
        self.cache = {}
        self.timestamps = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Retrieve cached value if not expired.
        
        Args:
            key: Cache key to retrieve
            
        Returns:
            Cached value if present and not expired, None otherwise
        """
        if key not in self.cache:
            return None
        
        if time.time() - self.timestamps[key] > self.ttl:
            # Expired - remove from cache
            del self.cache[key]
            del self.timestamps[key]
            return None
        
        return self.cache[key]
    
    def set(self, key: str, value: Any) -> None:
        """Store value in cache with current timestamp.
        
        Args:
            key: Cache key to store under
            value: Value to cache
        """
        self.cache[key] = value
        self.timestamps[key] = time.time()
    
    def clear(self) -> None:
        """Clear all cached data."""
        self.cache.clear()
        self.timestamps.clear()
