import time
import threading
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ModelCache:
    """Thread-safe model caching system"""
    
    def __init__(self, max_size: int = 100, ttl: int = 3600):
        self.max_size = max_size
        self.ttl = ttl  # Time to live in seconds
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._access_times: Dict[str, float] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache"""
        with self._lock:
            if key not in self._cache:
                return None
            
            # Check if expired
            if time.time() - self._cache[key]['timestamp'] > self.ttl:
                self._remove(key)
                return None
            
            # Update access time
            self._access_times[key] = time.time()
            return self._cache[key]['value']
    
    def set(self, key: str, value: Any) -> None:
        """Set item in cache"""
        with self._lock:
            # Remove oldest items if cache is full
            if len(self._cache) >= self.max_size and key not in self._cache:
                self._evict_oldest()
            
            self._cache[key] = {
                'value': value,
                'timestamp': time.time()
            }
            self._access_times[key] = time.time()
            
            logger.info(f"Cached item: {key}")
    
    def _remove(self, key: str) -> None:
        """Remove item from cache"""
        if key in self._cache:
            del self._cache[key]
        if key in self._access_times:
            del self._access_times[key]
    
    def _evict_oldest(self) -> None:
        """Evict least recently used item"""
        if not self._access_times:
            return
        
        oldest_key = min(self._access_times.keys(), key=lambda k: self._access_times[k])
        self._remove(oldest_key)
        logger.info(f"Evicted oldest item: {oldest_key}")
    
    def clear(self) -> None:
        """Clear all cached items"""
        with self._lock:
            self._cache.clear()
            self._access_times.clear()
            logger.info("Cache cleared")
    
    def get_status(self) -> Dict[str, Any]:
        """Get cache status"""
        with self._lock:
            return {
                'size': len(self._cache),
                'max_size': self.max_size,
                'ttl': self.ttl,
                'keys': list(self._cache.keys())
            }
    
    def get_cache_size(self) -> int:
        """Get current cache size"""
        with self._lock:
            return len(self._cache)