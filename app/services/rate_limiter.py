import time
from app.redis_client import token_bucket_script, redis_client
from typing import Tuple

def parse_rate_limit(rate_limit: str) -> Tuple[int, int]:
    # e.g., "10/min", "5/sec", "100/hour"
    try:
        parts = rate_limit.split('/')
        limit = int(parts[0])
        unit = parts[1].lower()
        if unit.startswith('sec'):
            window = 1
        elif unit.startswith('min'):
            window = 60
        elif unit.startswith('hour'):
            window = 3600
        else:
            window = 60 # Default
        return limit, window
    except:
        return 60, 60 # Default fallback

def check_limit(key: str, stats_key: str, rate_limit_str: str) -> Tuple[bool, int, int]:
    limit, window = parse_rate_limit(rate_limit_str)
    now = int(time.time())
    
    result = token_bucket_script(
        keys=[key, stats_key],
        args=[limit, window, now]
    )
    
    allowed = bool(result[0])
    tokens_remaining = int(result[1])
    
    return allowed, tokens_remaining, limit
