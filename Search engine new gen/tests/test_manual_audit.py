import sys
import os
import json
import uuid

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import RequestEnvelope
from mcp_server.audit import AuditHandler, AuditError, StorageAdapter

# Helper Mock
def create_mock_envelope(payload, resolved_meta):
    env = RequestEnvelope(
        internal_request_id=str(uuid.uuid4()),
        source="ui", 
        payload=payload,
        metadata={"resolved_tool": resolved_meta}
    )
    return env

def test_audit_success():
    # Setup
    payload = {
        "requester_id": "test_user",
        "intent_type": "read",
        "tool_id": "echo" # Usually in payload for Seg 3, but also in resolved_meta for Seg 4
    }
    resolved = {
        "tool_id": "echo",
        "risk_level": "low",
        "sandbox_profile": "none"
    }
    env = create_mock_envelope(payload, resolved)
    
    # Execute
    result = AuditHandler.audit_request(env)
    
    # Assert
    assert result.state == "audited"
    assert result.metadata["audit_context"]["audit_status"] == "created"
    audit_id = result.metadata["audit_context"]["audit_id"]
    print(f"Audit ID Created: {audit_id}")
    
    # Verify File Write
    with open(StorageAdapter.LOG_FILE_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        last_line = json.loads(lines[-1])
        assert last_line["audit_id"] == audit_id
        assert last_line["requester_id"] == "test_user"
    
    print("test_audit_success: PASS")

if __name__ == "__main__":
    # Clean up old log if exists (optional, or append)
    # if os.path.exists(StorageAdapter.LOG_FILE_PATH):
    #     os.remove(StorageAdapter.LOG_FILE_PATH)
    
    test_audit_success()
