from typing import Dict, Union, List, Any
from ..ingress.request_envelope import RequestEnvelope
from .capability_store import CapabilityStore
from .capability_checker import CapabilityChecker
from .error_codes import AuthorizationError
import logging

logger = logging.getLogger(__name__)

class AuthorizationHandler:
    """
    Segment 3: Authorization Gate
    Responsibility: Enforce capability-based authorization.
    """

    @staticmethod
    def authorize_request(envelope: RequestEnvelope) -> Union[RequestEnvelope, Dict[str, str]]:
        """
        Verifies if the requester has all required capabilities.
        
        Expected Payload Structure (from spec):
        payload: {
          requester_id: string,
          required_capabilities: array
          ... other params
        }
        
        Note: E2E and Validation previously didn't enforce `requester_id` in payload.
        We must assume the payload now carries this info, or the Envelope carries it.
        The spec input contract says:
        payload: { requester_id: string, required_capabilities: array }
        
        This implies our Validation Gate schemas for 'CallTool' might need updates to carry these fields,
        OR we treat them as 'meta' fields in the payload.
        
        For this implementation, we extract them from envelope.payload.
        """
        
        payload = envelope.payload
        requester_id = payload.get("requester_id")
        required_caps = payload.get("required_capabilities", [])

        # 1. Requester Existence Check
        if not requester_id:
             # If not provided, we can't authorize.
             # Is this 'REQUESTER_NOT_REGISTERED' or malformed? 
             # Spec says 'requester_not_registered' is a condition.
             return AuthorizationHandler._fail(AuthorizationError.REQUESTER_NOT_REGISTERED)

        granted_caps = CapabilityStore.get_capabilities(requester_id)
        if granted_caps is None:
            return AuthorizationHandler._fail(AuthorizationError.REQUESTER_NOT_REGISTERED)

        # 2. Capability Check
        # Ensure 'required_caps' is a list
        if not isinstance(required_caps, list):
             # This should have been validated by schema, but double check
             return AuthorizationHandler._fail(AuthorizationError.INVALID_CAPABILITY_REFERENCE)

        error = CapabilityChecker.check_capabilities(granted_caps, required_caps)
        if error:
            return AuthorizationHandler._fail(error)

        # 3. Success Transition
        return envelope.model_copy(update={"state": "authorized"})

    @staticmethod
    def _fail(error_code: AuthorizationError) -> Dict[str, str]:
        return {"error": error_code.value}
