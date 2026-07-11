from pydantic import BaseModel
from datetime import datetime

class ProxyCreate(BaseModel):
    target_url: str
    rate_limit: str

class ProxyResponse(BaseModel):
    proxy_id: str
    proxy_url: str
    api_key: str

class ProxyStats(BaseModel):
    allowed: int
    blocked: int
