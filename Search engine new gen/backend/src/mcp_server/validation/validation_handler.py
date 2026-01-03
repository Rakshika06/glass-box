from typing import Any, Dict, Union
from pydantic import ValidationError as PydanticValidationError
from ..ingress.request_envelope import RequestEnvelope
from .schema_validator import MCPRequest
from .error_codes import ValidationError
import logging

logger = logging.getLogger(__name__)

class ValidationHandler:
    """
    Segment 2: Validation Gate
    Responsibility: Structural enforcement.
    """

    @staticmethod
    def validate_request(envelope: RequestEnvelope) -> Union[RequestEnvelope, Dict[str, str]]:
        """
        Validates that the payload within the envelope matches strict MCP schemas.
        If valid, returns a new Envelope with state='validated' (or same envelope modified if we were using a builder, 
        but here we respect immutability by returning a fresh copy if we were actually changing state, 
        but the spec says 'validated_envelope' in output contract).
        
        Since our RequestEnvelope is frozen:
        We will return the SAME envelope object if valid, but conceptually 
        the system considers it 'passed' validation.
        The spec asks for `state: validated`.
        Wait, our RequestEnvelope has `state: str`. Since it's frozen, we must use `model_copy(update=...)`.
        """
        try:
            # 1. Strict Schema Validation
            # This automatically checks:
            # - Missing required fields
            # - Unknown fields (extra='forbid')
            # - Invalid types
            # - Enum mismatches (via Literal)
            # Use TypeAdapter for Union validation in Pydantic V2
            from pydantic import TypeAdapter
            adapter = TypeAdapter(MCPRequest)
            adapter.validate_python(envelope.payload)
            
            # 2. Check for "Free Text Execution" (Basic Heuristic as per spec)
            # The schemas already prevent arbitrary fields. 
            # If the method is not in our Union, it will fail schema validation.
            
            # 3. State Transition
            validated_envelope = envelope.model_copy(update={"state": "validated"})
            return validated_envelope

        except PydanticValidationError as e:
            # Map Pydantic errors to our error codes
            # We prioritize specific errors
            error_code = ValidationError.INVALID_SCHEMA
            
            for err in e.errors():
                if err['type'] == 'missing':
                    error_code = ValidationError.MISSING_REQUIRED_FIELD
                    break
                if err['type'] == 'extra_forbidden':
                    error_code = ValidationError.UNKNOWN_FIELD_PRESENT
                    break
            
            return ValidationHandler._fail(error_code)
            
        except Exception:
            return ValidationHandler._fail(ValidationError.INVALID_SCHEMA)

    @staticmethod
    def _fail(error_code: ValidationError) -> Dict[str, str]:
        return {"error": error_code.value}
