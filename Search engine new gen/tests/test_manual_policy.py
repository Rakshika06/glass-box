import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import IngressHandler, RequestEnvelope
from mcp_server.policy import PolicyHandler, PolicyError

# Helper to cheat and create a pre-filled envelope for Policy Testing
# (Skipping segments 1-4 for speed, but mocking their output)
def create_mock_envelope(payload, resolved_meta):
    # Base Envelope
    env = RequestEnvelope(
        source="ui", 
        payload=payload,
        metadata={"resolved_tool": resolved_meta} # Simulate Segment 4 output
    )
    return env

def test_policy_success_safe():
    payload = {"intent_type": "calculate"}
    resolved = {
        "tool_id": "add",
        "allowed_actions": ["call"],
        "risk_level": "low",
        "sandbox_profile": "none"
    }
    env = create_mock_envelope(payload, resolved)
    
    result = PolicyHandler.check_policy(env)
    
    assert result.state == "policy_approved"
    assert result.metadata["execution_conditions"]["confirmation_required"] == False
    print("test_policy_success_safe: PASS")

def test_policy_high_risk_confirm():
    payload = {"intent_type": "access_secrets"}
    resolved = {
        "tool_id": "secret_tool",
        "allowed_actions": ["call"],
        "risk_level": "high",
        "sandbox_profile": "isolated"
    }
    env = create_mock_envelope(payload, resolved)
    
    result = PolicyHandler.check_policy(env)
    
    assert result.state == "policy_approved"
    assert result.metadata["execution_conditions"]["confirmation_required"] == True
    print("test_policy_high_risk_confirm: PASS")

def test_policy_forbidden_combo():
    # Rule: intent=search + tool=script_execution -> BLOCK
    payload = {"intent_type": "search"}
    resolved = {
        "tool_id": "script_execution",
        "allowed_actions": ["call"],
        "risk_level": "medium",
        "sandbox_profile": "isolated_build_env"
    }
    env = create_mock_envelope(payload, resolved)
    
    result = PolicyHandler.check_policy(env)
    
    assert result["error"] == PolicyError.FORBIDDEN_TOOL_INTENT_COMBINATION
    print("test_policy_forbidden_combo: PASS")

def test_policy_forbidden_sandbox():
    payload = {"intent_type": "hack"}
    resolved = {
        "tool_id": "god_mode_tool",
        "allowed_actions": ["call"],
        "risk_level": "high",
        "sandbox_profile": "unrestricted_host_access" # FORBIDDEN
    }
    env = create_mock_envelope(payload, resolved)
    
    result = PolicyHandler.check_policy(env)
    
    assert result["error"] == PolicyError.SANDBOX_PROFILE_NOT_ALLOWED
    print("test_policy_forbidden_sandbox: PASS")

if __name__ == "__main__":
    test_policy_success_safe()
    test_policy_high_risk_confirm()
    test_policy_forbidden_combo()
    test_policy_forbidden_sandbox()
