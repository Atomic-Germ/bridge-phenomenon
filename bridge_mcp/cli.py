"""CLI entrypoint for the Bridge MCP package."""

from .server import mcp


def main():
    # Default to stdio for easy CLI use with MCP clients
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
