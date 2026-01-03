import os
import json
from typing import Any, Dict
from .error_codes import AuditError

class StorageAdapter:
    """
    Segment 6: Storage Adapter.
    Responsibility: Append-only local storage.
    """
    
    # Hardcoded path for this implementation, ideally config driven
    LOG_FILE_PATH = "audit_log.jsonl"
    
    @staticmethod
    def write_record(record_dict: Dict[str, Any]) -> None:
        """
        Appends the record to the log file (Sync).
        """
        try:
            with open(StorageAdapter.LOG_FILE_PATH, 'a', encoding='utf-8') as f:
                json_line = json.dumps(record_dict)
                f.write(json_line + "\n")
                f.flush()
        except IOError:
            raise Exception(AuditError.AUDIT_WRITE_FAILED.value)

    @staticmethod
    async def write_record_async(record_dict: Dict[str, Any]) -> None:
        """
        Async wrapper for write_record using a thread.
        """
        import anyio
        await anyio.to_thread.run_sync(StorageAdapter.write_record, record_dict)
