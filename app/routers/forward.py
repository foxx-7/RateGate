from fastapi import APIRouter, Depends, Request, Response
from app.dependencies import get_proxy_or_404
from app.models import Proxy
from app.services.rate_limiter import check_limit
from app.services.forwarder import forward_request

router = APIRouter()

@router.api_route("/p/{proxy_id}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"])
async def forward(request: Request, proxy_id: str, path: str, proxy: Proxy = Depends(get_proxy_or_404)):
    key = f"proxy:{proxy_id}"
    stats_key = f"proxy_stats:{proxy_id}"
    
    allowed, tokens, limit = check_limit(key, stats_key, proxy.rate_limit)
    
    if not allowed:
        return Response(
            content="Rate limit exceeded",
            status_code=429,
            headers={
                "X-RateLimit-Limit": str(limit),
                "X-RateLimit-Remaining": str(tokens),
                "Retry-After": "60" # In a real implementation this could be dynamic based on the window
            }
        )
    
    # Forward the request
    response = await forward_request(request, proxy.target_url, path)
    
    # Append rate limit headers
    response.headers["X-RateLimit-Limit"] = str(limit)
    response.headers["X-RateLimit-Remaining"] = str(tokens)
    
    return response
