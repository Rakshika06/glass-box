import asyncio
import time
from typing import Any, Dict, List, Tuple
from .sandbox_profiles import SandboxProfile
from .error_codes import ExecutionError
from .log_streamer import LogStreamer

class SandboxRunner:
    """
    Segment 7: Sandbox Runner
    Responsibility: Runs the tool in isolated manner (logically).
    """

    @staticmethod
    async def run_tool(
        tool_func: callable, 
        args: Dict[str, Any], 
        profile: SandboxProfile
    ) -> Dict[str, Any]:
        
        # 1. Enforce Start-up Constraints
        # (Mocking filesystem checks based on profile.allowed_paths if tool accessed files)
        
        start_time = time.time()
        status = "success"
        output = None
        logs = ""
        error_code = None
        
        try:
            # 2. Execute with Timeout (Profile limit)
             with LogStreamer.capture_logs() as (stdout, stderr):
                try:
                    if asyncio.iscoroutinefunction(tool_func):
                        output = await asyncio.wait_for(
                            tool_func(**args), 
                            timeout=profile.max_cpu_time_seconds
                        )
                    else:
                        # For blocking tools, we should run in thread to allow timeout
                        output = await asyncio.wait_for(
                            asyncio.to_thread(tool_func, **args),
                            timeout=profile.max_cpu_time_seconds
                        )
                except asyncio.TimeoutError:
                    raise Exception(ExecutionError.EXECUTION_TIMEOUT.value)
                except Exception as e:
                    # Capture crash
                    # If it's our own timeout, re-raise
                    if str(e) == ExecutionError.EXECUTION_TIMEOUT.value:
                        raise e
                    raise RuntimeError(str(e)) # Wrap to differentiate

                logs = stdout.getvalue() + stderr.getvalue()

        except Exception as e:
            status = "failed"
            msg = str(e)
            if msg == ExecutionError.EXECUTION_TIMEOUT.value:
                error_code = ExecutionError.EXECUTION_TIMEOUT
            else:
                error_code = ExecutionError.EXECUTION_CRASHED
                logs += f"\nCrash: {msg}"

        execution_time_ms = (time.time() - start_time) * 1000
        
        result = {
            "status": status,
            "execution_time_ms": execution_time_ms,
            "logs": logs,
            "output": output
        }
        
        if error_code:
            result["error_code"] = error_code

        return result
