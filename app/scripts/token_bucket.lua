local key = KEYS[1]
local stats_key = KEYS[2]
local limit = tonumber(ARGV[1])
local window_seconds = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last_update')
local tokens = tonumber(bucket[1])
local last_update = tonumber(bucket[2])

if tokens == nil then
    tokens = limit
    last_update = now
end

local elapsed = now - last_update
local rate = limit / window_seconds
local new_tokens = math.floor(elapsed * rate)

if new_tokens > 0 then
    tokens = math.min(limit, tokens + new_tokens)
    last_update = now
end

local allowed = 0
if tokens > 0 then
    tokens = tokens - 1
    allowed = 1
    redis.call('HINCRBY', stats_key, 'allowed', 1)
else
    redis.call('HINCRBY', stats_key, 'blocked', 1)
end

redis.call('HMSET', key, 'tokens', tokens, 'last_update', last_update)
redis.call('EXPIRE', key, window_seconds * 2)
redis.call('EXPIRE', stats_key, window_seconds * 10)

return {allowed, tokens}
