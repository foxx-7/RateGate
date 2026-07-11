import redis
from app.config import settings
import os

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

# Load Lua script
script_path = os.path.join(os.path.dirname(__file__), 'scripts', 'token_bucket.lua')
with open(script_path, 'r') as f:
    lua_script_content = f.read()

token_bucket_script = redis_client.register_script(lua_script_content)
