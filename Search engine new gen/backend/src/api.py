from fastapi import FastAPI, BackgroundTasks, WebSocket, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
import asyncio
import json
import logging
from typing import Dict, Any, AsyncGenerator

from mcp_server.server import MCPServer
from mcp_server.llm_service import LLMService
from mcp_server.tools.filesystem import grep_search, open_file

# Initialize Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp_api")

app = FastAPI(title="MCP Secure Server API")

# CORS (Allow frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Shared Server Instance
# We create one instance of the server.
mcp_server = MCPServer()

# Register Tools
mcp_server.register_tool("grep_search", grep_search)
mcp_server.register_tool("open_file", open_file)

# Initialize LLM Service (can fail if API key missing)
try:
    llm_service = LLMService()
except Exception as e:
    logger.error(f"Failed to init LLM Service: {e}")
    llm_service = None

class MCPRequestModel(BaseModel):
    source: str = "http_client"
    payload: Dict[str, Any]

@app.post("/mcp")
async def handle_mcp_request(request: MCPRequestModel):
    """
    Standard JSON-RPC Endpoint.
    """
    # Wrap in ingress format if needed, or pass directly if using a robust Ingress
    # Our Ingress expects {source, payload}
    
    # If source is frontend and intent is search/natural language, we translate first
    final_payload = request.payload
    
    # Check if this is a "Natural Language" request
    if request.payload.get("intent") == "search":
        # Extract the user's raw query
        user_query = request.payload.get("params", {}).get("arguments", {}).get("query")
        
        if user_query and llm_service:
            # Inject Event: "AI: Translating..."
            
            # Translate
            translation = await llm_service.translate_to_mcp(user_query)
            
            # The translation returns a FULL JSON-RPC object (id, method, params)
            # We need to wrap this into our "payload" structure for the pipeline.
            # But the pipeline expects an Envelope payload which mirrors the JSON-RPC + extra fields.
            
            # Merge translated RPC into final payload
            final_payload = translation
            # Preserve original ID if possible, or use the one from translation
            final_payload["id"] = request.payload.get("id")
            
            # Map method to intent if needed?
            # Standard MCP 'tools/call' maps to 'execute' intent in my pipeline logic?
            # Let's see: `intent = envelope.payload.get("intent", "execute")`
            # If the LLM returns `method: "tools/call"`, we should set `intent: "execute"`.
            
            final_payload["intent"] = "execute"
            
            # Attach auth info (since LLM doesn't know about user)
            final_payload["requester_id"] = "standard_user" # Hardcoded for demo
            final_payload["required_capabilities"] = ["use_echo", "use_grep"] # Grant implied caps
            
        elif not llm_service:
             return {"error": "LLM Service not available (Check API Key)"}

    # We construct the input wrapper
    # Map 'frontend' or others to valid RequestSource enum 'ui'
    valid_source = "ui" 
    if request.source in ["ai", "cli"]:
        valid_source = request.source

    wrapped_input = {
        "source": valid_source,
        "payload": final_payload
    }
    
    async def inject_event(msg):
        # We need to run this in the event loop since it's sync callback called from async context potentially?
        # Actually pipeline is async, but we might call observer synchronously.
        # Queue.put_nowait is synchronous and non-blocking.
        try:
            event_queue.put_nowait(msg)
        except Exception:
            pass

    response = await mcp_server.process_request(wrapped_input, observer=inject_event)
    return response

# Event Streaming for Visualization
# We need a way to stream the "Pipeline Events" to the UI.
# Since the server logic is synchronous/linear in `request_pipeline.py`, 
# we need to inject an "Observer".

# Simple in-memory event bus
event_queue = asyncio.Queue()

async def event_generator() -> AsyncGenerator[str, None]:
    while True:
        event = await event_queue.get()
        yield f"data: {event}\n\n"

@app.get("/events")
async def sse_events():
    return StreamingResponse(event_generator(), media_type="text/event-stream")

# We need to monkey-patch or modify the pipeline to emit events.
# For now, let's just emit a "ping" to prove it works in the next step.
# Ideally, we inject `event_queue` into the server.

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
