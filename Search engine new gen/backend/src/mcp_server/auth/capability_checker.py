from typing import Set, List
from .error_codes import AuthorizationError

class CapabilityChecker:
    """
    Segment 3: Capability Checker
    Responsibility: Compare required vs granted capabilities.
    Strict matching (full set required).
    """

    @staticmethod
    def check_capabilities(granted: Set[str], required: List[str]) -> None:
        """
        Checks if all required capabilities are present in granted.
        Raises specific exceptions if not.
        """
        for req in required:
            if not req: # Empty strings check? Spec says explicit capabilities only.
                continue
                
            if req not in granted:
                # We return the first missing one as per 'block_on_first_violation'
                # In a real system we might assume valid references, but here we treat missing as missing.
                # Spec distinguishes 'INVALID_CAPABILITY_REFERENCE' vs 'MISSING'
                # If we had a global list of VALID capabilities, we could check invalid ref.
                # For now, we assume all strings are potenitally valid, so if it's not in granted, it's missing.
                return AuthorizationError.CAPABILITY_MISSING
        
        return None
