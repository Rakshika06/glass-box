import sys
import os
import json
import uuid
import asyncio

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.ingress import RequestEnvelope
from mcp_server.execution import ExecutionHandler, SandboxProfiles, SandboxRunner

# Simple Tool Mocks
def mock_echo_tool(text=""):
    print(f"Echoing: {text}")
    return text

import time
def mock_slow_tool(seconds=1):
    print("Sleeping...")
    time.sleep(seconds)
    return "Done"

async def mock_async_slow_tool(seconds=1):
    print("Async Sleeping...")
    await asyncio.sleep(seconds)
    return "Done"

class MockRegistry:
    def get_tool(self, name):
        if name == "echo": return mock_echo_tool
        if name == "slow": return mock_slow_tool
        if name == "async_slow": return mock_async_slow_tool
        return None

# Helpers
def create_audited_envelope(payload, resolved_meta):
    env = RequestEnvelope(
        internal_request_id=str(uuid.uuid4()),
        source="ui", 
        payload=payload,
        metadata={
            "resolved_tool": resolved_meta,
            "audit_context": {"audit_id": "test-audit-123"}
        }
    )
    return env

async def test_exec_success():
    handler = ExecutionHandler(MockRegistry())
    
    payload = {
        "id": 1,
        "method": "tools/call",
        "params": {"name": "echo", "arguments": {"text": "Hello Sandbox"}}
    }
    resolved = {
        "tool_id": "echo",
        "sandbox_profile": "none"
    }
    env = create_audited_envelope(payload, resolved)
    
    resp = await handler.execute_request(env)
    
    assert "result" in resp
    assert resp["result"]["content"][0]["text"] == "Hello Sandbox"
    assert resp["result"]["_audit"]["audit_id"] == "test-audit-123"
    print("test_exec_success: PASS")

async def test_exec_timeout():
    handler = ExecutionHandler(MockRegistry())
    
    # Profile "isolated" has 2s CPU limit
    # We ask to sleep 3s
    payload = {
        "id": 2,
        "method": "tools/call",
        "params": {"name": "async_slow", "arguments": {"seconds": 3}}
    }
    resolved = {
        "tool_id": "async_slow",
        "sandbox_profile": "isolated" 
    }
    env = create_audited_envelope(payload, resolved)
    
    resp = await handler.execute_request(env)
    
    assert "error" in resp
    # The error message should contain EXECUTION_TIMEOUT
    # Note: `execute_request` returns JSON-RPC error wrapped
    assert "EXECUTION_TIMEOUT" in resp["error"]["message"]
    print("test_exec_timeout: PASS")

async def test_exec_no_audit_block():
    handler = ExecutionHandler(MockRegistry())
    
    env = RequestEnvelope(
        internal_request_id="no-audit",
        source="ui", 
        payload={"id":3}, 
        metadata={} # MISSING AUDIT ID
    )
    
    resp = await handler.execute_request(env)
    
    assert "error" in resp
    assert "NO_AUDIT_ID" in resp["error"]["message"]
    print("test_exec_no_audit_block: PASS")

if __name__ == "__main__":
    async def main():
        await test_exec_success()
        await test_exec_timeout()
        await test_exec_no_audit_block()
    
    asyncio.run(main())
