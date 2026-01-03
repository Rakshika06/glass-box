import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import RequestEnvelope, IngressHandler
from mcp_server.resolution import ResolutionHandler, ToolRegistry

def debug_resolution():
    print("Definitions:", [t.tool_id for t in ToolRegistry.list_definitions()])
    
    req_3 = {
        "source": "ui",
        "payload": {
            "jsonrpc": "2.0",
            "id": "3",
            "method": "tools/call",
            "requester_id": "admin_user",
            "required_capabilities": ["use_echo"],
            "params": {
                "name": "echo",
                "arguments": {"text": "A" * 10} # Shortened for debug
            }
        }
    }
    
    # Simulate Ingress
    env = IngressHandler.accept_request(req_3)
    if isinstance(env, dict):
        print("Ingress Failed:", env)
        return

    # Simulate Auth (skip, assume passed)
    # env state is 'sealed', Resolution expects 'authorized' (but usually doesn't enforce state check in logic, mostly implicit)
    # Let's verify if ResolutionHandler checks state? It doesn't seem to enforce strict input state in my code, strictly structure.
    
    handler = ResolutionHandler()
    result = handler.resolve_request(env)
    
    if isinstance(result, dict):
        print("Resolution Failed:", result)
    else:
        print("Resolution Success:", result.metadata.get("resolved_tool"))

if __name__ == "__main__":
    debug_resolution()
