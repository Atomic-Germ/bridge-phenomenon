#!/usr/bin/env bash
# Run the Bridge MCP server
TRANSPORT=${1:-stdio}
python -m bridge_mcp "$TRANSPORT"