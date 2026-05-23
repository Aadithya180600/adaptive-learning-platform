"""Cache utilities for the adaptive learning platform."""

from cache.redis_cache import SemanticCache, get_cache

__all__ = ['SemanticCache', 'get_cache']
