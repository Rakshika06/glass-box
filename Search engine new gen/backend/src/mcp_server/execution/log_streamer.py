import io
import contextlib

class LogStreamer:
    """
    Segment 7: Log Streamer
    Captures raw stdout/stderr during execution.
    """
    
    @staticmethod
    @contextlib.contextmanager
    def capture_logs():
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        # We assume single-threaded capture for MVP
        with contextlib.redirect_stdout(stdout_capture), contextlib.redirect_stderr(stderr_capture):
            yield (stdout_capture, stderr_capture)
