from typing import Dict, Union, Any
from ..ingress.request_envelope import RequestEnvelope
from .policy_evaluator import PolicyEvaluator
from .error_codes import PolicyError
import logging

logger = logging.getLogger(__name__)

class PolicyHandler:
    """
    Segment 5: Policy Handler
    Responsibility: Enforce global safety.
    """

    @staticmethod
    def check_policy(envelope: RequestEnvelope) -> Union[RequestEnvelope, Dict[str, str]]:
        
        # Extract resolved tool metadata attached in Segment 4
        # It's in envelope.metadata["resolved_tool"]
        resolved_tool = envelope.metadata.get("resolved_tool")
        if not resolved_tool:
            # Should have been blocked by previous segment (Resolution)
            # Or this segment shouldn't be reached.
            return PolicyHandler._fail(PolicyError.POLICY_VIOLATION) # Fallback

        # Evaluate
        error = PolicyEvaluator.evaluate(envelope.payload, resolved_tool)
        if error:
            return PolicyHandler._fail(error)
            
        # Calculate Conditions
        confirmation = PolicyEvaluator.needs_confirmation(resolved_tool.get("risk_level"))
        
        execution_conditions = {
            "confirmation_required": confirmation,
            "enforced_sandbox_profile": resolved_tool.get("sandbox_profile")
        }
        
        # Success Transition
        # Attach execution_conditions to metadata (keeping envelope immutable-ish via copy)
        # Spec says output: execute_conditions in success contract. 
        # We'll put it in metadata.
        
        existing_meta = envelope.metadata.copy()
        existing_meta["execution_conditions"] = execution_conditions
        
        return envelope.model_copy(update={
            "state": "policy_approved",
            "metadata": existing_meta
        })

    @staticmethod
    def _fail(error_code: PolicyError) -> Dict[str, str]:
        return {"error": error_code.value}
