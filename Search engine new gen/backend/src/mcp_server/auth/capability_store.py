from typing import Dict, List, Set, Optional

class CapabilityStore:
    """
    Segment 3: Capability Store
    Responsibility: Load and provide static capabilities.
    """
    
    # Static definition as per spec (no external calls)
    # In a real app, this might be loaded from a config file on startup.
    # Map: requester_id -> set of granted capabilities
    _STATIC_STORE: Dict[str, Set[str]] = {
        "admin_user": {"manage_server", "use_echo", "use_calculator", "READ_INDEX"},
        "standard_user": {"use_echo", "use_grep", "open_file"},
        "guest_user": set()
    }

    @staticmethod
    def get_capabilities(requester_id: str) -> Optional[Set[str]]:
        """
        Returns the set of capabilities for a requester.
        Returns None if requester is not registered.
        """
        return CapabilityStore._STATIC_STORE.get(requester_id)
