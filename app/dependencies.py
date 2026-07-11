from fastapi import Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Proxy
from app.services.rate_limiter import check_limit

def get_proxy_or_404(proxy_id: str, db: Session = Depends(get_db)) -> Proxy:
    proxy = db.query(Proxy).filter(Proxy.id == proxy_id).first()
    if not proxy:
        raise HTTPException(status_code=404, detail="Proxy not found")
    return proxy

def verify_api_key(proxy_id: str, x_api_key: str = Header(..., alias="X-API-Key"), db: Session = Depends(get_db)):
    proxy = get_proxy_or_404(proxy_id, db)
    if proxy.api_key != x_api_key:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return proxy

def check_global_rate_limit(request: Request):
    client_ip = request.client.host if request.client else "127.0.0.1"
    key = f"ratelimit:global:{client_ip}"
    stats_key = f"ratelimit:global_stats:{client_ip}"
    
    allowed, tokens, limit = check_limit(key, stats_key, "20/min")
    
    if not allowed:
        raise HTTPException(status_code=429, detail="Too many requests to management API")
