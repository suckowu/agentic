from __future__ import annotations

import argparse
import os

import httpx
from mcp.server.fastmcp import FastMCP

DEFAULT_API_URL = "http://127.0.0.1:8000"


def create_server(kind: str) -> FastMCP:
    if kind not in {"taxi", "airplane"}:
        raise ValueError("kind must be 'taxi' or 'airplane'")

    api_url = os.getenv("TRANSFER_API_URL", DEFAULT_API_URL).rstrip("/")
    server = FastMCP(
        name=f"{kind}-transfer",
        instructions=(
            f"Use this server to answer questions about {kind} transfer data "
            "and its table/column comments."
        ),
    )

    async def get_api(path: str) -> object:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{api_url}{path}")
            response.raise_for_status()
            return response.json()

    @server.tool(
        name=f"get_{kind}_transfer",
        description=f"Download all {kind} transfer records from the REST API.",
    )
    async def get_transfer() -> object:
        return await get_api(f"/{kind}/transfer")

    @server.tool(
        name=f"get_{kind}_schema",
        description=f"Get table and column comments for {kind} transfers.",
    )
    async def get_schema() -> object:
        return await get_api(f"/{kind}/schema")

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a transfer MCP server")
    parser.add_argument("kind", choices=("taxi", "airplane"))
    args = parser.parse_args()
    create_server(args.kind).run(transport="stdio")


if __name__ == "__main__":
    main()
