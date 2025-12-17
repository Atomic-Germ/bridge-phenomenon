"""Simple example: call the Bridge ritual functions locally."""
import asyncio
from bridge_mcp import server


async def run():
    print("INTRO:\n", await server.bridge_introduce())
    print("\nMANIFEST:\n", await server.bridge_manifest("test clarity", depth=3))
    print("\nPHILOSOPHIZE:\n", await server.bridge_philosophize("What to focus on now?", style="meditative"))


if __name__ == "__main__":
    asyncio.run(run())
