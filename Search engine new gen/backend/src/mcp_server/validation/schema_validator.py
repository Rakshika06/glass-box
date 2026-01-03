from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field

# Base class for all MCP Client Requests we accept
class MCPRequestBase(BaseModel):
    model_config = ConfigDict(extra='forbid') # strict: no unknown fields
    jsonrpc: Literal["2.0"]
    id: Union[str, int]
    method: str
    params: Optional[Dict[str, Any]] = None
    # Authorization fields in the TOP LEVEL payload or PARAMS?
    # The user spec says "payload: { requester_id: ..., required_capabilities: ... }"
    # In standard MCP, 'payload' usually refers to the whole JSON data if used in a wrapper,
    # OR it refers to the 'params' object if we are talking strictly about the RPC method arguments.
    # HOWEVER, the Ingress "IncomingRequestWrapper" had `payload: Dict[str, Any]`.
    # And Envelope has `payload: Dict[str, Any]`.
    #
    # IF the envelope.payload IS the JSON-RPC object (id, method, params),
    # THEN `requester_id` must be inside THAT object.
    # 
    # Let's add them to the Base Schema as Optional (since Initialize might not need them, or they are ubiquitous).
    # Actually, spec says: "requester_without_capabilities_is_denied".
    # So they are essentially REQUIRED for authorized operations.
    
    requester_id: str
    required_capabilities: List[str] = Field(default_factory=list)
    
    # Intent for branching pipelines (Execution vs Search)
    intent: Literal["execute", "search", "inspect"] = "execute"

# Specific Schemas for allowed methods
# 1. Initialize
class InitializeParams(BaseModel):
    model_config = ConfigDict(extra='forbid')
    protocolVersion: str
    capabilities: Dict[str, Any]
    clientInfo: Dict[str, Any]

class InitializeRequest(MCPRequestBase):
    method: Literal["initialize"]
    params: InitializeParams

# 2. Call Tool
class CallToolParams(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str = Field(..., min_length=1)
    arguments: Dict[str, Any]

class CallToolRequest(MCPRequestBase):
    method: Literal["tools/call"]
    params: CallToolParams

# 3. List Tools
class ListToolsParams(BaseModel):
    model_config = ConfigDict(extra='forbid')
    cursor: Optional[str] = None

class ListToolsRequest(MCPRequestBase):
    method: Literal["tools/list"]
    params: Optional[ListToolsParams] = None

# Union of all valid requests with Discriminator
try:
    from typing import Annotated
    from pydantic import Tag
    # Pydantic V2 Discriminated Union
    MCPRequest = Annotated[
        Union[InitializeRequest, CallToolRequest, ListToolsRequest],
        Field(discriminator='method')
    ]
except ImportError:
    # Fallback or standard union if older pydantic (but we requested >=2.0)
    MCPRequest = Union[InitializeRequest, CallToolRequest, ListToolsRequest]
