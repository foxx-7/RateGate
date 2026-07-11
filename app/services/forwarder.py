import httpx
from fastapi import Request
from fastapi.responses import StreamingResponse

client = httpx.AsyncClient()

async def forward_request(request: Request, target_url: str, path: str):
    url = f"{target_url}/{path}"
    if request.url.query:
        url = f"{url}?{request.url.query}"
    
    # Exclude headers that should not be forwarded (like host)
    headers = dict(request.headers)
    headers.pop("host", None)
    
    async def stream_generator(response):
        async for chunk in response.aiter_bytes():
            yield chunk

    # We need to stream the response back
    req = client.build_request(
        method=request.method,
        url=url,
        headers=headers,
        content=await request.body()
    )
    
    response = await client.send(req, stream=True)
    
    # Return StreamingResponse
    return StreamingResponse(
        stream_generator(response),
        status_code=response.status_code,
        headers={k: v for k, v in response.headers.items() if k.lower() not in ("content-length", "transfer-encoding")}
    )
