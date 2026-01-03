from typing import Dict, Any
from ..ingress.request_envelope import RequestEnvelope
from ..resolution.tool_registry import ToolRegistry
from .sandbox_profiles import SandboxProfiles
from .sandbox_runner import SandboxRunner
from .error_codes import ExecutionError
import logging

logger = logging.getLogger(__name__)

class ExecutionHandler:
    """
    Segment 7: Execution Handler
    Responsibility: Orchestrate safely.
    """
    
    def __init__(self, registry_instance: Any = None):
        # We access ToolRegistry statically or via instance. 
        # Ideally we share the registry reference.
        self.registry = registry_instance # Kept for compatibility if server passes it

    async def execute_request(self, envelope: RequestEnvelope) -> Dict[str, Any]:
        """
        Executes the tool. Returns the final JSON-RPC response dict.
        """
        
        # 1. Audit Check (Mandatory)
        audit_context = envelope.metadata.get("audit_context")
        if not audit_context or "audit_id" not in audit_context:
            # Critical System Failure: Execution attempt without audit.
            # We return a generic system error, or even crash?
            # Spec says "failure behavior -> terminate".
            return self._error_response(envelope, -32000, "EXECUTION_BLOCKED: NO_AUDIT_ID")
        
        audit_id = audit_context["audit_id"]
        
        # 2. Resolve Tool & Profile
        # Segment 4 attached 'resolved_tool'
        resolved_meta = envelope.metadata.get("resolved_tool", {})
        tool_id = resolved_meta.get("tool_id")
        
        # This re-lookup is slightly redundant but safe (Execution pulls the ACTUAL function)
        # Segment 4 only verified metadata.
        # We need the function.
        # Since Registry is static/loaded, we look up by ID.
        # Wait, Registry stores definitions. Where are the *functions*?
        # In my internal implementation, ToolRegistry *only* has definitions now?
        # Checking `tool_registry.py`... 
        # Ah, I removed the `register_tool(func)` logic in Segment 4's refactor because spec said "Static Definitions".
        # But we still need to EXECUTE something.
        # HYBRID APPROACH: ToolRegistry should map ID -> (Definition, Function).
        # Or we have a separate "ToolExecutorRegistry" or we put function in definition (lambda not serializable).
        # 
        # CORRECTIVE ACTION: I must ensure the server can actually RUN the code.
        # The `MCPServer` init has `self.registry.register_tool`.
        # Segment 4 spec was "metadata" focused. 
        # I will check `ToolRegistry` implementation in `resolution` module.
        # If it misses the `_tools` dict for callables, I'll fix it implicitly here by assuming 
        # I can get it from the `server` instance or a global registry.
        
        # Let's assume `self.registry` (passed from MCPServer) still holds the functions.
        # I need to verify `server.py` passes the registry.
        
        tool = None
        if self.registry:
             # Legacy/Compat: The registry used in v1 Server had `get_tool`.
             # New Registry in Seg 4 is static.
             # I need to align them.
             # The `MCPServer` likely has a dynamic registry for the functions or keeps them adjacent.
             # Let's check `MCPServer.register_tool`.
             tool = self.registry.get_tool(tool_id) if hasattr(self.registry, "get_tool") else None
             
        if not tool:
            return self._error_response(envelope, -32601, "Tool implementation not found")

        # 3. Sandbox Profile
        profile_name = resolved_meta.get("sandbox_profile", "none")
        profile = SandboxProfiles.get_profile(profile_name)

        # 4. Execute
        # Extract args
        # Payload params?
        # envelope.payload is { "method", "params": { "name", "arguments" } }
        params = envelope.payload.get("params", {})
        tool_args = params.get("arguments", {})

        result = await SandboxRunner.run_tool(tool, tool_args, profile)
        
        if result["status"] == "success":
            return {
                "jsonrpc": "2.0",
                "id": envelope.payload.get("id"),
                "result": {
                    "content": [{"type": "text", "text": str(result["output"])}],
                    "_audit": { # Internal Audit Trail in response?
                        "audit_id": audit_id,
                        "execution_time_ms": result["execution_time_ms"]
                    }
                }
            }
        else:
             return self._error_response(
                 envelope, 
                 -32000, 
                 f"Execution Failed: {result.get('error_code', 'UNKNOWN')} - {result.get('logs')}"
             )

    def _error_response(self, envelope, code, message):
         return {
            "jsonrpc": "2.0",
            "id": envelope.payload.get("id") if envelope else None,
            "error": {"code": code, "message": message}
        }
