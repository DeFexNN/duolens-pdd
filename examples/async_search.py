import asyncio

from pinduoduo import AsyncPinduoduoClient


async def main() -> None:
    async with AsyncPinduoduoClient.from_env() as client:
        for product in await client.search_by_image("product.jpg", limit=30):
            print(product.id, product.title, product.similarity_score)


if __name__ == "__main__":
    asyncio.run(main())
