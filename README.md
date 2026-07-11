# RateGate

A minimal rate-limiting reverse proxy built with FastAPI, PostgreSQL, and Redis.

## Features

- **Token Bucket Rate Limiting:** Implemented via Redis Lua scripting for atomic operations and no race conditions.
- **Dynamic Proxies:** Create a reverse proxy for any target URL with a custom rate limit on the fly.
- **Self-Protection:** The management API itself is rate-limited using the exact same underlying mechanism.
- **Minimal UI:** Includes a simple, beautiful frontend to manage your proxies.

## Stack
- Python 3 / FastAPI
- PostgreSQL
- Redis
- Docker / Docker Compose

## Setup

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   **Note:** `.env` must never be committed to git.
2. Start the database and redis using Docker Compose:
   ```bash
   docker-compose up -d
   ```
3. Install the required dependencies (`fastapi`, `uvicorn[standard]`, `sqlalchemy`, `psycopg2-binary`, `redis`, `httpx`, `pydantic-settings`):
   ```bash
   pip install fastapi uvicorn[standard] sqlalchemy psycopg2-binary redis httpx pydantic-settings
   ```
4. Run the API:
   ```bash
   uvicorn app.main:app --reload
   ```

### Running the Mock Server (UI Testing)

If you just want to preview the frontend UI and test the API flow without setting up PostgreSQL and Redis, you can run the lightweight mock server:
```bash
python3 mock_server.py
```
This will start a local server on port 8000 that serves the UI and provides dummy responses for the proxy generation and stats endpoints.

## Why Lua + Redis?

Implementing a token bucket requires reading the current token count, calculating the time elapsed to refill, checking if there are enough tokens, and then decrementing and saving the new state. Doing this over multiple Redis calls introduces a race condition where concurrent requests could allow more traffic than permitted.

By packaging this logic into a Lua script, Redis executes the entire refill-and-consume sequence atomically. This ensures accurate limits even under high concurrency.

## API Reference

The management endpoints are rate-limited to 20 requests/minute per client IP to prevent abuse.

### 1. Create a Proxy
- **Endpoint:** `POST /proxies`
- **Body (JSON):**
  ```json
  {
    "target_url": "https://api.example.com",
    "rate_limit": "10/min"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "proxy_id": "abc123xyz",
    "proxy_url": "http://yourdomain.com/p/abc123xyz",
    "api_key": "secret-key-123"
  }
  ```

### 2. Use the Proxy (Forwarding)
- **Endpoint:** `ANY /p/{proxy_id}/{path}`
- **Description:** Forwards your request directly to `{target_url}/{path}`. Appends rate limit headers (`X-RateLimit-Limit`, `X-RateLimit-Remaining`) to the response.
- **Rate Limit Exceeded:** Returns `429 Too Many Requests` with a `Retry-After` header.

### 3. Get Proxy Stats
- **Endpoint:** `GET /proxies/{proxy_id}/stats`
- **Headers:** `X-API-Key: {api_key}`
- **Response (200 OK):**
  ```json
  {
    "allowed": 1024,
    "blocked": 12
  }
  ```

### 4. Delete a Proxy
- **Endpoint:** `DELETE /proxies/{proxy_id}`
- **Headers:** `X-API-Key: {api_key}`
- **Response (200 OK):**
  ```json
  {
    "status": "deleted"
  }
  ```
