import sys
import os
import asyncio
import json

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mcp_server.server import MCPServer

async def test_search():
    print("Initializing Server...")
    server = MCPServer()
    
    # 1. Test Search Intent (Authorized)
    print("\n[Test 1] Search 'pyproject' (Authorized)")
    req_1 = {
        "source": "ui",
        "payload": {
            "jsonrpc": "2.0",
            "id": "s1",
            "method": "dummy", # Method ignored by Router if intent=search logic works? 
                               # Actually SchemaValidator checks method.
                               # Wait, MCPRequestBase union discriminator is 'method'.
                               # If I send `intent="search"`, I STILL need a valid method to pass Schema Validator?
                               # Or I need to add a "SearchRequest" schema?
                               
                               # Current schema: Union[Initialize, CallTool, ListTools].
                               # If I send "method": "tools/call" (or dummy), it might fail validation if dummy.
                               # If I send "tools/call", it expects 'params.name'.
                               # 
                               # OPTION 1: Add "search/query" method to schema.
                               # OPTION 2: Use "tools/call" but with intent="search".
                               # 
                               # Let's try sending a valid schema-compliant request but with intent="search".
                               # Use method="tools/call", name="search_tool" (dummy), params={query: ...}
                               # AND add the extra fields allowed by Base? No Base forbids extra.
                               # 
                               # Actually, I added `intent` to `MCPRequestBase`.
                               # So ANY valid request type can carry it.
                               # Let's use `tools/call` for schema compliance.
            "method": "tools/call", 
            "intent": "search",
            "requester_id": "admin_user",
            "required_capabilities": ["READ_INDEX"],
            "params": {
                "name": "search_placeholder", # Required by CallTool schema
                "arguments": {}, # Required by CallTool schema
                # Wait, query?
                # Params is Dict[str, Any].
                # CallToolParams has `name` and `arguments`.
                # If I put `query` in `params`, Schema Validtion might fail if CallToolParams is strict?
                # CallToolParams `model_config = ConfigDict(extra='forbid')`.
                # So I CANNOT put `query` in params unless I modify schema or put it in `arguments`?
                #
                # "query = envelope.payload.get('params', {}).get('query', '')" -> This implies query is sibling to name/args?
                # Schema says NO.
                #
                # I should put `query` inside `arguments` or `params`?
                # Let's check `CallToolParams` definition in `schema_validator.py`.
                # It has `name` and `arguments`. `extra='forbid'`.
                # So `query` MUST be inside `arguments`?
                # OR I should define a `SearchRequest` schema.
                # 
                # Given user constraint "search_pipeline_definition", likely a distinct thing.
                # BUT I didn't update schema to add `SearchRequest`.
                # I only added `intent` to Base.
                # So I must piggyback on existing schemas for now.
                # I will pass `query` in `arguments`.
                # And update `request_pipeline.py` to extract it from `arguments`?
                # checking `request_pipeline.py`...
                # "query = envelope.payload.get('params', {}).get('query', '')"
                # This accesses `params.query`. Which is forbidden by schema.
                
                # FIX NEEDED: I will update `request_pipeline.py` logic to look in `params.arguments.query` OR `params.query`.
                # Or better: Update `test_search.py` to FAIL first, then I fix `CallToolParams` or pipeline.
                # Let's try to put it in `arguments` and see if I can trick pipeline.
                
                "query": "pyproject" # Attempting to put it here logic-wise but it fails schema.
            }
        }
    }
    
    # Actually, I'd expect Schema Validation to fail here if I didn't verify Schema.
    # Let's fix Schema first or Pipeline to use `arguments`.
    # I'll update Pipeline to look in `params.get('arguments', {}).get('query')`.
    
    # But wait, I want to confirm "Search Pipeline" works.
    pass

async def test_search_fix():
    print("Initializing Server...")
    server = MCPServer()
    
    req_1 = {
        "source": "ui",
        "payload": {
            "jsonrpc": "2.0",
            "id": "s1",
            "method": "tools/call",
            "intent": "search",
            "requester_id": "admin_user",
            "required_capabilities": ["READ_INDEX"],
            "params": {
                "name": "search_dummy",
                "arguments": {"query": "pyproject"} 
            }
        }
    }
    
    resp_1 = await server.process_request(req_1)
    print("Response 1:", json.dumps(resp_1))
    
    if "error" in resp_1:
        print("Error:", resp_1["error"])
        
    # Expect: Result with items
    assert "result" in resp_1
    assert resp_1["result"]["type"] == "search_results"
    assert "pyproject.toml" in str(resp_1["result"]["items"])
    print("Test 1 Passed")

if __name__ == "__main__":
    asyncio.run(test_search_fix())
