import asyncio
import httpx

async def fetch_api(client, url):
    try:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()

    except httpx.HTTPError as exc:
        return {
            "success": False,
            "url": url,
            "error": str(exc)
        }


async def main():

    async with httpx.AsyncClient(timeout=30) as client:

        results = await asyncio.gather(
            fetch_api(client, url1),
            fetch_api(client, url2),
            fetch_api(client, url3)
        )

        for result in results:

            if isinstance(result, dict) and result.get("success") is False:
                print("API failed:", result["url"])
                continue

            print("API successful:", result)