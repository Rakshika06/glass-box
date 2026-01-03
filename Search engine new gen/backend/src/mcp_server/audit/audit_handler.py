from typing import Dict, Union, Any
from ..ingress.request_envelope import RequestEnvelope
from .audit_logger import AuditLogger
from .error_codes import AuditError

class AuditHandler:
    """
    Segment 6: Audit Handler
    Responsibility: Orchestrate audit creation.
    """

    @staticmethod
    async def audit_request(envelope: RequestEnvelope) -> Union[RequestEnvelope, Dict[str, str]]:
        
        # Extract data from envelope
        try:
            # 1. Gather Context
            resolved_tool = envelope.metadata.get("resolved_tool", {})
            
            audit_id = await AuditLogger.create_and_log_async(
                internal_request_id=envelope.internal_request_id,
                requester_id=envelope.payload.get("requester_id", "unknown"),
                source=envelope.source,
                intent_type=envelope.payload.get("intent_type", "unknown"),
                tool_id=resolved_tool.get("tool_id", "unknown"),
                action="call", # Simplification. Ideally explicit.
                risk_level=resolved_tool.get("risk_level", "unknown"),
                sandbox_profile=resolved_tool.get("sandbox_profile", "unknown")
            )
            
            # Success Transition
            existing_meta = envelope.metadata.copy()
            existing_meta["audit_context"] = {
                "audit_id": audit_id,
                "audit_status": "created"
            }
            
            return envelope.model_copy(update={
                "state": "audited",
                "metadata": existing_meta
            })

        except Exception as e:
            # If writing failed
            return AuditHandler._fail(AuditError.AUDIT_WRITE_FAILED)

    @staticmethod
    def _fail(error_code: AuditError) -> Dict[str, str]:
        return {"error": error_code.value}
