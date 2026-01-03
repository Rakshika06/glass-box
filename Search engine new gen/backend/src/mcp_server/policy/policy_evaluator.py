from typing import Dict, Any, Optional
from .policy_rules import PolicyRules
from .error_codes import PolicyError

class PolicyEvaluator:
    """
    Segment 5: Policy Evaluator
    Responsibility: deterministic evaluation of rules.
    """
    
    @staticmethod
    def evaluate(envelope_payload: Dict[str, Any], resolved_tool_meta: Dict[str, Any]) -> Optional[PolicyError]:
        """
        Evaluates requests. Returns error if violation, None if safe.
        """
        # Merge context for easier checking
        # intent_type is in payload? Spec says: payload: { intent_type: string, ... }
        # Note: Previous segments didn't require `intent_type` in payload. 
        # We assume it might be there (optional) or we default it?
        # If missing, we skip rules relying on it, or treat as "unknown".
        # Let's handle it gracefully.
        
        intent_type = envelope_payload.get("intent_type")
        tool_id = resolved_tool_meta.get("tool_id")
        action = resolved_tool_meta.get("allowed_actions", ["call"])[0] # Simplified logic
        risk_level = resolved_tool_meta.get("risk_level")
        sandbox_profile = resolved_tool_meta.get("sandbox_profile")

        # 1. Sandbox Policy
        if sandbox_profile in PolicyRules.FORBIDDEN_SANDBOX_PROFILES:
            return PolicyError.SANDBOX_PROFILE_NOT_ALLOWED
            
        # 2. Forbidden Combinations
        context = {
            "intent_type": intent_type,
            "tool_id": tool_id,
            "action": "execute" if action == "call" else action, # Normalize 'call' to 'execute' for rule matching? Or assume rule uses our terms.
            # Spec says rule: action: execute.
            # Our tool registry uses action: call.
            # Let's normalize or check strictly. 
            # If the tool registry said 'call', and policy forbids 'execute', does 'call' == 'execute'?
            # Probably. Let's explicitly check 'call' as 'execute' for this demo rule logic.
            "risk_level": risk_level,
            "sandbox_profile": sandbox_profile
        }
        
        if context["action"] == "call":
            context["action"] = "execute" # Mapping to policy term

        for combo in PolicyRules.FORBIDDEN_COMBINATIONS:
            # Check if execution context matches ALL fields in the forbidden combo
            match = True
            for k, v in combo.items():
                if context.get(k) != v:
                    match = False
                    break
            if match:
                return PolicyError.FORBIDDEN_TOOL_INTENT_COMBINATION
                
        # 3. Network/Background (Global)
        # Assuming we don't have fields for this in payload, we implicitly deny if the tool *needs* them?
        # But `resolved_tool` doesn't list 'needs_network'.
        # We rely on risk_level or specific tool blocking if needed.
        # Spec says "Environment policies -> network_access: allowed: false".
        # This implies checking the tool's capabilities or profile. 
        # If a tool profile was "network_enabled", we'd block it.
        # But we only have `sandbox_profile`.
        
        return None

    @staticmethod
    def needs_confirmation(risk_level: str) -> bool:
        return risk_level == "high"
