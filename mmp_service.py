import asyncio
import time
import httpx

PROVIDERS = {
    "branch": {
        "url": "https://api2.branch.io/v1/export",
        "params": {"app_id": "br_101", "date": "2026-12-12"},
        "headers": {"Authorization": "Bearer branch_key_123"},
    },
    "adjust": {
        "url": "https://api.adjust.com/kpis/v1/app_202",
        "params": {"kpis": "installs,clicks", "utc_offset": "+05:30"},
        "headers": {"Authorization": "Token adjust_tok_456"},
    },
    "singular": {
        "url": "https://api.singular.net/api/v2.0/reporting",
        "params": {"start_date": "2026-12-12", "format": "json"},
        "headers": {"Authorization": "singular_key_789"},
    },
    "appsflyer": {
        "url": "https://hq1.appsflyer.com/api/agg-data/export/app_303",
        "params": {"from": "2026-12-12", "to": "2026-12-12"},
        "headers": {"authorization": "af_token_999"},
    },
}

MOCK_RESPONSES = {
    "api2.branch.io": (200, {"provider": "branch", "installs": 1420, "revenue": 3250.50}),
    "api.adjust.com": (200, {"provider": "adjust", "installs": 1390, "clicks": 18400}),
    "api.singular.net": (503, {"error": "Service temporarily unavailable"}),
    "hq1.appsflyer.com": (200, {"provider": "appsflyer", "installs": 1455, "cost": 980.00}),
}

async def mock_api_server(request: httpx.Request) -> httpx.Response:
    await asyncio.sleep(0.5)
    status, payload = MOCK_RESPONSES[request.url.host]
    return httpx.Response(status_code=status, json=payload)

async def fetch_provider(client: httpx.AsyncClient, name: str, cfg: dict):
    resp = await client.get(
        cfg["url"],
        params=cfg["params"],
        headers=cfg["headers"],
        timeout=5.0,
    )
    #By default, httpx (and requests) does not raise an error when an API returns a 4xx or 5xx status code (like 401 Unauthorized, 404 Not Found, or 503 Service Unavailable)—it still returns a Response object.
    #resp.raise_for_status() checks the HTTP status code:
    resp.raise_for_status()
    return name, resp.json()

async def fetch_all_mmp_data() -> dict:
    start = time.perf_counter()
    transport = httpx.MockTransport(mock_api_server)

    async with httpx.AsyncClient(transport=transport) as client:
        tasks = [
            fetch_provider(client, name, cfg)
            for name, cfg in PROVIDERS.items()
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    success_data = {}
    errors = {}

    for name, res in zip(PROVIDERS.keys(), results):
        if isinstance(res, Exception):
            errors[name] = str(res)
        else:
            data = res
            success_data[name] = data

    return {
        "elapsed_seconds": round(time.perf_counter() - start, 2),
        "data": success_data,
        "errors": errors,
    }



