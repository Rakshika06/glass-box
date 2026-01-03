import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import IngressHandler, RequestEnvelope, IngressError

def test_valid_enveloping():
    raw = {
        "source": "ui",
        "payload": {"command": "echo", "args": ["hello"]}
    }
    result = IngressHandler.accept_request(raw)
    
    assert isinstance(result, RequestEnvelope)
    assert result.source == "ui"
    assert result.payload["command"] == "echo"
    assert result.internal_request_id is not None
    assert result.received_at is not None
    assert result.state == "sealed"
    print("test_valid_enveloping: PASS")

def test_missing_wrapper():
    raw = {"payload": {}} # Missing source
    result = IngressHandler.accept_request(raw)
    assert result == {"error": IngressError.MALFORMED_REQUEST_WRAPPER}
    print("test_missing_wrapper: PASS")

def test_immutability():
    raw = {
        "source": "cli",
        "payload": {}
    }
    envelope = IngressHandler.accept_request(raw)
    try:
        envelope.source = "ai" # Should fail
        print("test_immutability: FAIL (Modification allowed)")
    except Exception as e:
        print(f"test_immutability: PASS (Caught expected error: {type(e).__name__})")

if __name__ == "__main__":
    test_valid_enveloping()
    test_missing_wrapper()
    test_immutability()
