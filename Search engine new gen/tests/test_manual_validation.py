import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import IngressHandler, RequestEnvelope
from mcp_server.validation import ValidationHandler, ValidationError

def create_envelope(payload):
    raw = {"source": "ui", "payload": payload}
    return IngressHandler.accept_request(raw)

def test_valid_call_tool():
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "echo",
            "arguments": {"text": "hello"}
        }
    }
    envelope = create_envelope(payload)
    result = ValidationHandler.validate_request(envelope)
    
    if not isinstance(result, RequestEnvelope):
        print(f"FAILED: Result is {result}")
    
    assert isinstance(result, RequestEnvelope)
    assert result.state == "validated"
    print("test_valid_call_tool: PASS")

def test_invalid_schema_missing_version():
    payload = {
        "id": 1,
        "method": "tools/call",
        "params": {"name": "echo", "arguments": {}}
    } # Missing jsonrpc
    envelope = create_envelope(payload)
    result = ValidationHandler.validate_request(envelope)
    
    # We expect missing field error or invalid schema
    assert result["error"] in [ValidationError.MISSING_REQUIRED_FIELD, ValidationError.INVALID_SCHEMA]
    print(f"test_invalid_schema_missing_version: PASS ({result['error']})")

def test_unknown_field():
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list",
        "extra_field": "not_allowed"
    }
    envelope = create_envelope(payload)
    result = ValidationHandler.validate_request(envelope)
    
    assert result["error"] == ValidationError.UNKNOWN_FIELD_PRESENT
    print("test_unknown_field: PASS")

def test_invalid_method():
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "dangerous/exec", # Not in approved union
        "params": {}
    }
    envelope = create_envelope(payload)
    result = ValidationHandler.validate_request(envelope)
    
    assert result["error"] == ValidationError.INVALID_SCHEMA
    print("test_invalid_method: PASS")

if __name__ == "__main__":
    test_valid_call_tool()
    test_invalid_schema_missing_version()
    test_unknown_field()
    test_invalid_method()
