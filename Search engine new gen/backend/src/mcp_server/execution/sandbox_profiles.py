from typing import List, Dict
from pydantic import BaseModel

class SandboxProfile(BaseModel):
    name: str # e.g. "read_only_fs"
    allowed_paths: List[str]
    allow_network: bool
    max_cpu_time_seconds: int
    max_memory_mb: int

class SandboxProfiles:
    """
    Segment 7: Static Sandbox Profiles.
    """
    
    PROFILES: Dict[str, SandboxProfile] = {
        "none": SandboxProfile(
            name="none",
            allowed_paths=[],
            allow_network=False,
            max_cpu_time_seconds=5,
            max_memory_mb=128
        ),
        "read_only_fs": SandboxProfile(
            name="read_only_fs",
            allowed_paths=["/tmp/safe_read"],
            allow_network=False,
            max_cpu_time_seconds=10,
            max_memory_mb=256
        ),
        "isolated": SandboxProfile(
            name="isolated",
            allowed_paths=[],
            allow_network=False,
            max_cpu_time_seconds=2,
            max_memory_mb=64
        ),
        # Example for the 'secret_tool' used in policy tests
        "unrestricted_host_access": SandboxProfile(
            name="unrestricted_host_access",
            allowed_paths=["/"],
            allow_network=True,
            max_cpu_time_seconds=60,
            max_memory_mb=1024
        )
    }

    @staticmethod
    def get_profile(name: str) -> SandboxProfile:
        return SandboxProfiles.PROFILES.get(name, SandboxProfiles.PROFILES["none"])
