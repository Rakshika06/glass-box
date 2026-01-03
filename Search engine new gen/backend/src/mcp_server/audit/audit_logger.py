from typing import Dict, Any, Optional
from .audit_schema import AuditRecord
from .storage_adapter import StorageAdapter
from .error_codes import AuditError

class AuditLogger:
    """
    Segment 6: Audit Logger
    Responsibility: Create and persist records.
    """
    
    @staticmethod
    async def create_and_log_async(
        internal_request_id: str,
        requester_id: str,
        source: str,
        intent_type: str,
        tool_id: str,
        action: str,
        risk_level: str,
        sandbox_profile: str
    ) -> Optional[str]:
        """
        Async creation and logging.
        """
        try:
            record = AuditRecord(
                internal_request_id=internal_request_id,
                requester_id=requester_id,
                source=source,
                intent_type=intent_type,
                tool_id=tool_id,
                action=action,
                risk_level=risk_level,
                sandbox_profile=sandbox_profile
            )
            
            await StorageAdapter.write_record_async(record.model_dump())
            return record.audit_id
            
        except Exception as e:
            raise e 
    
    @staticmethod
    def create_and_log(
        internal_request_id: str,
        requester_id: str,
        source: str,
        intent_type: str,
        tool_id: str,
        action: str,
        risk_level: str,
        sandbox_profile: str
    ) -> Optional[str]:
        """
        Creates an AuditRecord and writes it to storage.
        Returns audit_id if success, Raises exception if fail.
        """
        
        try:
            record = AuditRecord(
                internal_request_id=internal_request_id,
                requester_id=requester_id,
                source=source,
                intent_type=intent_type,
                tool_id=tool_id,
                action=action,
                risk_level=risk_level,
                sandbox_profile=sandbox_profile
            )
            
            StorageAdapter.write_record(record.model_dump())
            return record.audit_id
            
        except Exception as e:
            # Log exception internally if needed?
            # Re-raise as domain error or return None/Error
            raise e 
