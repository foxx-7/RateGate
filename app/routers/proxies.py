from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Proxy
from app.schemas import ProxyCreate, ProxyResponse, ProxyStats
from app.dependencies import verify_api_key, check_global_rate_limit
from app.redis_client import redis_client

router = APIRouter(prefix="/proxies", dependencies=[Depends(check_global_rate_limit)])

@router.post("", response_model=ProxyResponse)
def create_proxy(request: Request, proxy_data: ProxyCreate, db: Session = Depends(get_db)):
    proxy = Proxy(target_url=proxy_data.target_url, rate_limit=proxy_data.rate_limit)
    db.add(proxy)
    db.commit()
    db.refresh(proxy)
    
    base_url = str(request.base_url).rstrip("/")
    proxy_url = f"{base_url}/p/{proxy.id}"
    
    return ProxyResponse(
        proxy_id=proxy.id,
        proxy_url=proxy_url,
        api_key=proxy.api_key
    )

@router.get("/{proxy_id}/stats", response_model=ProxyStats)
def get_proxy_stats(proxy: Proxy = Depends(verify_api_key)):
    stats_key = f"proxy_stats:{proxy.id}"
    stats = redis_client.hgetall(stats_key)
    
    allowed = int(stats.get("allowed", 0))
    blocked = int(stats.get("blocked", 0))
    
    return ProxyStats(allowed=allowed, blocked=blocked)

@router.delete("/{proxy_id}")
def delete_proxy(proxy: Proxy = Depends(verify_api_key), db: Session = Depends(get_db)):
    db.delete(proxy)
    db.commit()
    return {"status": "deleted"}
