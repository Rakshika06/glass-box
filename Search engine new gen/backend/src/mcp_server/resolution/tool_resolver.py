from typing import Optional
from .tool_registry import ToolRegistry, ToolDefinition
from .error_codes import ResolutionError

class ToolResolver:
    """
    Segment 4: Tool Resolver
    Responsibility: Match request to tool definition strictly.
    """
    
    @staticmethod
    def resolve(tool_id: str, action: str) -> Optional[ToolDefinition]:
        """
        Resolves the tool and validates the action.
        Returns ToolDefinition if successful, raises ResolutionError (string or enum) if not.
        Wait, we want to return specific errors.
        """
        def_ = ToolRegistry.get_definition(tool_id)
        if not def_:
            return None # Maps to TOOL_NOT_FOUND
            
        if action not in def_.allowed_actions:
            # We return a specific sentinel or raise? 
            # The Handler handles the error mapping.
            # Let's return a specific error-like object or raise.
            raise ValueError(ResolutionError.ACTION_NOT_SUPPORTED.value)
            
        return def_
