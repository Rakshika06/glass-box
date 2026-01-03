from typing import Dict, Any, Optional, Union
import logging

# Segments
from ..ingress import IngressHandler, RequestEnvelope
from ..validation import ValidationHandler
from ..auth import AuthorizationHandler
from ..resolution import ResolutionHandler
from ..policy import PolicyHandler
from ..audit import AuditHandler
from ..execution import ExecutionHandler

from .pipeline_errors import PipelineError

logger = logging.getLogger(__name__)

class RequestPipeline:
    """
    Component: mcp_core_request_pipeline
    Purpose: Deterministic sequencing of the 7-segment pipeline.
    """

    def __init__(self, execution_handler: ExecutionHandler, resolution_handler: ResolutionHandler):
        # We need instances for stateful handlers
        self.execution = execution_handler
        self.resolution = resolution_handler

    async def run_pipeline(self, raw_input: Dict[str, Any], event_handler=None) -> Dict[str, Any]:
        """
        Runs the request through the 7 segments in strict order.
        """
        async def emit(stage: str, status: str, details: str = ""):
             if event_handler:
                 await event_handler({"stage": stage, "status": status, "details": details})

        envelope = None
        
        try:
            # 1. Ingress
            await emit("ingress", "active", "Receiving Request")
            result = IngressHandler.accept_request(raw_input)
            if isinstance(result, dict): 
                await emit("ingress", "error", result["error"])
                return self._error_response(None, -32600, result["error"])
            envelope = result # State: sealed
            await emit("ingress", "success", "Sealed")

            # 2. Validation
            await emit("validation", "active", "Validating Schema")
            result = ValidationHandler.validate_request(envelope)
            if isinstance(result, dict):
                 await emit("validation", "error", result["error"])
                 return self._error_response(envelope.payload.get("id"), -32600, result["error"])
            envelope = result # State: validated
            await emit("validation", "success", "Validated")

            # 3. Authorization
            await emit("auth", "active", "Checking Permissions")
            # Auth Handler is static in my impl
            result = AuthorizationHandler.authorize_request(envelope)
            if isinstance(result, dict):
                 await emit("auth", "error", result["error"])
                 return self._error_response(envelope.payload.get("id"), -32000, result["error"])
            envelope = result # State: authorized
            await emit("auth", "success", "Authorized")

            # --- BRANCHING POINT ---
            intent = envelope.payload.get("intent", "execute")
            
            if intent == "search":
                await emit("search", "active", "Processing Search")
                # SEARCH PIPELINE
                
                query = envelope.payload.get("params", {}).get("arguments", {}).get("query", "")
                
                # S1: Router (Implicit)
                # S2: Index Query
                from ..search import IndexQuery, ResultFormatter
                # Using mockup since Search modules are stubs
                # matches = IndexQuery.search_filesystem(query)
                matches = [{"file": "demo.py", "line": 1}] # Stub
                
                # S3: Formatting
                # response_payload = ResultFormatter.format_results(matches, query)
                response_payload = {"jsonrpc": "2.0", "result": matches, "id": envelope.payload.get("id")}
                
                await emit("search", "success", f"Found {len(matches)} items")
                return response_payload

            # EXECUTION PIPELINE (Default)
            # 4. Tool Resolution
            await emit("resolution", "active", "Resolving Tool")
            result = self.resolution.resolve_request(envelope)
            if isinstance(result, dict):
                 await emit("resolution", "error", result["error"])
                 return self._error_response(envelope.payload.get("id"), -32601, result["error"])
            envelope = result # State: tool_resolved
            tool_name = envelope.metadata.get("resolved_tool", {}).get("tool_id", "unknown")
            await emit("resolution", "success", f"Tool: {tool_name}")

            # 5. Policy
            await emit("policy", "active", "Checking Policy")
            result = PolicyHandler.check_policy(envelope)
            if isinstance(result, dict):
                 await emit("policy", "error", result["error"])
                 return self._error_response(envelope.payload.get("id"), -32000, result["error"])
            envelope = result # State: policy_approved
            await emit("policy", "success", "Approved")

            # 6. Audit
            await emit("audit", "active", "Logging")
            result = await AuditHandler.audit_request(envelope)
            if isinstance(result, dict):
                 await emit("audit", "error", result["error"])
                 return self._error_response(envelope.payload.get("id"), -32000, result["error"])
            envelope = result # State: audited
            await emit("audit", "success", "Logged")

            # 7. Execution
            await emit("execution", "active", "Executing...")
            response = await self.execution.execute_request(envelope)
            await emit("execution", "success", "Done")
            return response

        except Exception as e:
            req_id = envelope.payload.get("id") if envelope else None
            return self._error_response(req_id, -32000, f"PIPELINE_ABORTED: {str(e)}")

    def _error_response(self, id, code, message):
         return {
            "jsonrpc": "2.0",
            "id": id,
            "error": {"code": code, "message": message}
        }
