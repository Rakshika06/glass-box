from typing import Dict, Union, Any
from ..ingress.request_envelope import RequestEnvelope
from .tool_resolver import ToolResolver
from .error_codes import ResolutionError
import logging

logger = logging.getLogger(__name__)

class ResolutionHandler:
    """
    Segment 4: Resolution Handler
    Responsibility: Orchestrate resolution and attach metadata.
    """
    
    def __init__(self, registry: Any = None):
        # registry arg is deprecated/unused in this static version but kept for signature compatibility if needed
        pass

    def resolve_request(self, envelope: RequestEnvelope) -> Union[RequestEnvelope, Dict[str, str]]:
        method = envelope.payload.get("method")
        
        # We only resolve tools for `tools/call`. 
        # `tools/list` is a system capability, not a specific tool resolution (or is resolved to 'system'?).
        # The spec implies `tool_id` in payload.
        # For standard MCP `tools/call`, the `tool_id` is passed in `params.name`.
        
        if method == "tools/call":
            params = envelope.payload.get("params", {})
            tool_id = params.get("name")
            action = "call" # MCP tool calls are 'call' actions by default
            
            if not tool_id:
                 # Should be caught by schema, but double check
                 return ResolutionHandler._fail(ResolutionError.TOOL_NOT_FOUND)

            try:
                definition = ToolResolver.resolve(tool_id, action)
                if not definition:
                    return ResolutionHandler._fail(ResolutionError.TOOL_NOT_FOUND)
                
                # Check Tool Capability Mismatch?
                # The spec says: "tool_capability_binding_must_match_authorization_context"
                # "tool_capability_mismatch" is a failure condition.
                # This implies checking if the requester HAS the tool's required_capability?
                # Segment 3 checked 'required_capabilities' requested by user.
                # BUT Segment 4 knows the tool's ACTUAL required capability.
                # If the tool requires 'admin' but the user only requested 'basic' (and got authorized for it),
                # this check should fail if the user doesn't HAVE 'admin'.
                # OR does it mean the USER must have *explicitly requested* the capability this tool needs?
                # Generally: User must HAVE the capability.
                # Since we don't carry the user's *granted* capabilities in the envelope (only that they passed Auth),
                # we might rely on the payload's `required_capabilities` list being accurate (as verified by Auth).
                # 
                # Let's assume: The Payload's `required_capabilities` (verified in Seg 3) MUST include the tool's `required_capability`.
                
                payload_req_caps = envelope.payload.get("required_capabilities", [])
                if definition.required_capability not in payload_req_caps:
                     return ResolutionHandler._fail(ResolutionError.TOOL_CAPABILITY_MISMATCH)

                # Success: Attach Resolved Metadata to Envelope
                # We update the 'metadata' field we just added to RequestEnvelope
                resolved_info = definition.model_dump()
                
                return envelope.model_copy(update={
                    "state": "tool_resolved",
                    "metadata": {"resolved_tool": resolved_info}
                })

            except ValueError as e:
                # Catch specific resolution errors raised by resolver
                if e.args[0] == ResolutionError.ACTION_NOT_SUPPORTED.value:
                    return ResolutionHandler._fail(ResolutionError.ACTION_NOT_SUPPORTED)
                return ResolutionHandler._fail(ResolutionError.INVALID_TOOL_DEFINITION)

        return envelope.model_copy(update={"state": "tool_resolved"})

    @staticmethod
    def _fail(error_code: ResolutionError) -> Dict[str, str]:
        return {"error": error_code.value}
