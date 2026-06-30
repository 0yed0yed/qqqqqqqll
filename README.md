# Endpoints
- `GET /health` 
- `GET /status` 
- `GET /active`
- `GET /start?uid=<UID>`
- `GET /stop?uid=<UID>`
- `GET /info?uid=<UID>` 

# Optional auth
Set `API_KEY` env var. Then all requests (except `/` and `/health`) require `?key=<API_KEY>` or `X-API-Key` header.

# Keep-alive

#تمام يا صحبوب 🤣