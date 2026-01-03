import uuid
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

class AuditRecord(BaseModel):
    """
    Segment 6: Strict Audit Record Definition.
    Immutable, append-only.
    """
    model_config = ConfigDict(frozen=True)
    
    audit_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    audit_created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    internal_request_id: str
    requester_id: str
    source: str
    intent_type: str
    tool_id: str
    action: str
    risk_level: str
    sandbox_profile: str
    policy_decision: Literal["approved"] = "approved"
    
    # Execution status is initial
    execution_status: str = "not_started"
    
