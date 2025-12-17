"""Compatibility shim: provide a minimal FastMCP stub when real `mcp` package is not available.

This allows importing and running unit tests without installing the full MCP dependencies.
"""

try:
    from mcp.server.fastmcp import FastMCP  # type: ignore
except Exception:
    class FastMCP:
        def __init__(self, *args, **kwargs):
            self._tools = {}

        def tool(self, *args, **kwargs):
            def decorator(f):
                # No-op: keep the original function, but allow it to be used directly.
                return f
            return decorator

        def resource(self, *args, **kwargs):
            def decorator(f):
                return f
            return decorator

        def run(self, *args, **kwargs):
            raise RuntimeError("FastMCP is not installed; install 'mcp[cli]' to run the server.")
