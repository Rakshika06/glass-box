from enum import Enum
from typing import Any, Dict
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
import uuid

class RequestSource(str, Enum):
    UI = "ui"
    AI = "ai"
    CLI = "cli"

class RequestEnvelope(BaseModel):
    """
    Immutable internal envelope for requests.
    Once created, this cannot be modified.
    """
    model_config = ConfigDict(frozen=True)

    internal_request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    received_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    source: RequestSource
    payload: Dict[str, Any]
    state: str = "sealed"
    # Metadata attached by downstream gates (Resolution, etc.)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class IncomingRequestWrapper(BaseModel):
    """
    The expected structure of the incoming untrusted request.
    This is used ONLY to extract fields for the envelope.
    """
    source: RequestSource
    payload: Dict[str, Any]
