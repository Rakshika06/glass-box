from typing import Dict, Any, Optional
import logging
from .ingress import IngressHandler, RequestEnvelope, IngressError
from .validation import ValidationHandler, ValidationError
from .auth import AuthorizationHandler, AuthorizationError
from .resolution import ResolutionHandler, ToolRegistry, ResolutionError
from .policy import PolicyHandler, PolicyError
from .audit import AuditLogger
from .execution import ExecutionHandler
from .mcp_core import RequestPipeline

logger = logging.getLogger(__name__)

class MCPServer:
    def __init__(self):
        self.registry = ToolRegistry()
        # Initialize Handlers
        # Ingress (Static)
        # Validation (Static)
        # Auth (Static)
        self.resolution = ResolutionHandler(self.registry)
        # Policy (Static)
        # Audit (Static)
        self.execution = ExecutionHandler(self.registry)
        
        # Core Pipeline
        self.pipeline = RequestPipeline(self.execution, self.resolution)
        
    def register_tool(self, name: str, func: callable):
        self.registry.register_tool(name, func)
        
    async def process_request(self, raw_input: Dict[str, Any], observer: Optional[callable] = None) -> Dict[str, Any]:
        """
        Orchestrates the 7-segment pipeline via Core Request Pipeline.
        """
        # Initialize Pipeline with required instances
        # Note: We create it per request or once?
        # The handlers are instances, so we can create it once in __init__?
        # Let's create it once in __init__ for efficiency.
        # But here we just need to call it.
        # Let's assume self.pipeline exists.
        
        return await self.pipeline.run_pipeline(raw_input, event_handler=observer)

    def _error_response(self, id, code, message):
         # Kept for fallback or internal use, though Pipeline handles its own errors
        return {
            "jsonrpc": "2.0",
            "id": id,
            "error": {"code": code, "message": message}
        }
            
    def _error_response(self, id, code, message):
        return {
            "jsonrpc": "2.0",
            "id": id,
            "error": {"code": code, "message": message}
        }
