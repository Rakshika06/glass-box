from typing import Dict, List, Any
from pydantic import BaseModel

class PolicyRules:
    """
    Segment 5: Static global policy rules.
    """
    
    FORBIDDEN_SANDBOX_PROFILES = {
        "unrestricted_host_access", 
        "host_network_access"
    }
    
    # Simple list of forbidden combos (represented as dicts to match against)
    FORBIDDEN_COMBINATIONS = [
        {"intent_type": "search", "tool_id": "script_execution"},
        {"intent_type": "inspect", "risk_level": "high"},
        {"action": "execute", "sandbox_profile": "read_only_fs"}
    ]
    
    # Execution Limits
    MAX_EXECUTION_TIME_SECONDS = 300
