from typing import Dict, List, Optional
from pydantic import BaseModel, ConfigDict

class ToolDefinition(BaseModel):
    """
    Static definition of a tool.
    output_contract: resolved_tool structure.
    """
    model_config = ConfigDict(frozen=True)
    tool_id: str
    purpose: str
    required_capability: str
    risk_level: str # low | medium | high
    sandbox_profile: str
    allowed_actions: List[str]
    # We also need to store the implementation function to be used by Execution Gate
    # But Execution Gate retrieves it. For Resolution Gate, we just need metadata.
    # We can keep them separate or linked. Ideally, Execution Gate uses the SAME registry.

class ToolRegistry:
    """
    Segment 4: Tool Registry
    Responsibility: Load static tool definitions.
    """
    
    _DEFINITIONS: Dict[str, ToolDefinition] = {
        "echo": ToolDefinition(
            tool_id="echo",
            purpose="Echoes input text",
            required_capability="use_echo",
            risk_level="low",
            sandbox_profile="none",
            allowed_actions=["call"]
        ),
        "add": ToolDefinition(
            tool_id="add",
            purpose="Adds two numbers",
            required_capability="use_calculator",
            risk_level="low",
            sandbox_profile="none",
            allowed_actions=["call"]
        ),
        "secret_tool": ToolDefinition(
            tool_id="secret_tool",
            purpose="Access secret info",
            required_capability="manage_server",
            risk_level="high",
            sandbox_profile="isolated",
            allowed_actions=["call"]
        )
    }

    @staticmethod
    def get_definition(tool_id: str) -> Optional[ToolDefinition]:
        return ToolRegistry._DEFINITIONS.get(tool_id)

    @staticmethod
    def list_definitions() -> List[ToolDefinition]:
        return list(ToolRegistry._DEFINITIONS.values())

    # --- Runtime Execution Support ---
    # To support the Execution Gate, we need to map IDs to actual callables.
    _FUNCTIONS: Dict[str, callable] = {}

    @staticmethod
    def register_tool(name: str, func: callable) -> None:
        """
        Registers a runtime implementation for a tool.
        """
        ToolRegistry._FUNCTIONS[name] = func

    @staticmethod
    def get_tool(name: str) -> Optional[callable]:
        """
        Retrieves the runtime implementation.
        """
        return ToolRegistry._FUNCTIONS.get(name)
