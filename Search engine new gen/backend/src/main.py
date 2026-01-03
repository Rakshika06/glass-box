import asyncio
import sys
import json
import logging
from mcp_server.server import MCPServer

# Setup Logging
logging.basicConfig(level=logging.INFO, filename="server.log", 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

async def main():
    server = MCPServer()
    
    # Register built-in tools
    server.register_tool("echo", lambda text: text)
    server.register_tool("add", lambda a, b: a + b)
    
    # Read from Stdin (simulating stdio transport)
    reader = sys.stdin
    writer = sys.stdout
    
    # Simple loop for line-based JSON-RPC (standard MCP uses valid JSON-RPC framing)
    # We assume one JSON object per line for simplicity in this demo wrapper
    try:
        for line in sys.stdin:
            if not line.strip():
                continue
            try:
                # Wrap in Ingress wrapper format
                # The CLI/Client would typically send raw JSON-RPC.
                # But our Ingress expects {source, payload}.
                # So we wrap it here assuming source=cli
                
                raw_rpc = json.loads(line)
                wrapped_input = {
                    "source": "cli",
                    "payload": raw_rpc
                }
                
                response = await server.process_request(wrapped_input)
                
                print(json.dumps(response))
                sys.stdout.flush()
            except json.JSONDecodeError:
                print(json.dumps({"jsonrpc": "2.0", "error": {"code": -32700, "message": "Parse error"}, "id": None}))
                sys.stdout.flush()
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    asyncio.run(main())
