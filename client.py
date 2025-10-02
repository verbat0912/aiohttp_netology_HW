import asyncio
import aiohttp

async def main():
    async with aiohttp.ClientSession() as session:
        response = await session.post(
            "http://localhost:8080/ads",
            json={"title": "Batmobile",
                  "description": "The Batmobile is the fictional "
                                 "land vehicle driven by the superhero Batman",
                  "creator_name": "Batman"
                  }
        )
        print(response.status)
        print(await response.json())



asyncio.run(main())