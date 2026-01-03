import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import IngressHandler
from mcp_server.validation import ValidationHandler
from mcp_server.auth import AuthorizationHandler
from mcp_server.resolution import ResolutionHandler, ResolutionError

def create_valid_auth_envelope(payload):
    # 1. Ingress
    raw = {"source": "ui", "payload": payload}
    envelope = IngressHandler.accept_request(raw)
    # 2. Validation
    envelope = ValidationHandler.validate_request(envelope)
    # 3. Auth (Assume payload has correct caps for simplicity of this test)
    envelope = AuthorizationHandler.authorize_request(envelope)
    return envelope

def test_resolution_success():
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "requester_id": "admin_user", # Has 'use_echo'
        "required_capabilities": ["use_echo"],
        "params": {
            "name": "echo",
            "arguments": {"text": "hello"}
        }
    }
    envelope = create_valid_auth_envelope(payload)
    
    # 4. Resolution
    # We need a handler instance (since we used local methods, static might be better but I made it instance based in v1)
    # Wait, my refactored handler has `__init__` but `resolve_request` is instance method.
    handler = ResolutionHandler()
    result = handler.resolve_request(envelope)
    
    assert result.state == "tool_resolved"
    assert result.metadata["resolved_tool"]["tool_id"] == "echo"
    print("test_resolution_success: PASS")

def test_resolution_fail_not_found():
    payload = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "requester_id": "admin_user",
        "required_capabilities": ["use_echo"],
        "params": {
            "name": "ghost_tool",
            "arguments": {}
        }
    }
    envelope = create_valid_auth_envelope(payload)
    
    handler = ResolutionHandler()
    result = handler.resolve_request(envelope)
    
    assert result["error"] == ResolutionError.TOOL_NOT_FOUND
    print("test_resolution_fail_not_found: PASS")

def test_resolution_fail_cap_mismatch():
    # Use 'add' tool which requires 'use_calculator'
    # But user only asks for 'use_echo' (and presumably only has that, though auth passed)
    # The Resolution Gate checks: Tool required ('use_calculator') must be in Payload required list.
    payload = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "requester_id": "admin_user",
        "required_capabilities": ["use_echo"], # Missing 'use_calculator'
        "params": {
            "name": "add",
            "arguments": {"a": 1, "b": 2}
        }
    }
    envelope = create_valid_auth_envelope(payload)
    
    handler = ResolutionHandler()
    result = handler.resolve_request(envelope)
    
    assert result["error"] == ResolutionError.TOOL_CAPABILITY_MISMATCH
    print("test_resolution_fail_cap_mismatch: PASS")

if __name__ == "__main__":
    test_resolution_success()
    test_resolution_fail_not_found()
    test_resolution_fail_cap_mismatch()
