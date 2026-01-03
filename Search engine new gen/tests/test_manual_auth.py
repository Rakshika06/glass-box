import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import IngressHandler
from mcp_server.validation import ValidationHandler
from mcp_server.auth import AuthorizationHandler, AuthorizationError

def create_and_validate(payload):
    # 1. Ingress
    raw = {"source": "ui", "payload": payload}
    envelope = IngressHandler.accept_request(raw)
    
    # 2. Validation
    envelope = ValidationHandler.validate_request(envelope)
    return envelope

def test_auth_success():
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "requester_id": "admin_user",
        "required_capabilities": ["use_echo"],
        "params": {
            "name": "echo",
            "arguments": {"text": "hello"}
        }
    }
    envelope = create_and_validate(payload)
    
    # 3. Auth
    result = AuthorizationHandler.authorize_request(envelope)
    
    # Assert
    assert result.state == "authorized"
    print("test_auth_success: PASS")

def test_auth_fail_missing_cap():
    payload = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "requester_id": "standard_user", # Has 'use_echo'
        "required_capabilities": ["manage_server"], # Does NOT have 'manage_server'
        "params": {
            "name": "add",
            "arguments": {"a": 1, "b": 2}
        }
    }
    envelope = create_and_validate(payload)
    
    # 3. Auth
    result = AuthorizationHandler.authorize_request(envelope)
    
    assert result["error"] == AuthorizationError.CAPABILITY_MISSING
    print("test_auth_fail_missing_cap: PASS")

def test_auth_fail_unknown_user():
    payload = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "requester_id": "unknown_hacker",
        "required_capabilities": [],
        "params": {
            "name": "echo",
            "arguments": {"text": "hi"}
        }
    }
    envelope = create_and_validate(payload)
    
    result = AuthorizationHandler.authorize_request(envelope)
    
    assert result["error"] == AuthorizationError.REQUESTER_NOT_REGISTERED
    print("test_auth_fail_unknown_user: PASS")

if __name__ == "__main__":
    test_auth_success()
    test_auth_fail_missing_cap()
    test_auth_fail_unknown_user()
