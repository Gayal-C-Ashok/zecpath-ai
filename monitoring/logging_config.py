# monitoring/logging_config.py
"""Structured logging configuration for the Zecpath AI system.

Defines separate loggers for API calls, model outputs, errors, and audit trails.
Uses the existing :pymod:`utils.logger` (loguru) as the base logger.
"""

from utils import logger
from typing import Dict

# Base logger (configured in utils/logger.py)
BASE_LOGGER = logger

# Log schemas – keys that each log entry should contain
API_LOG_SCHEMA: Dict[str, str] = {
    "timestamp": "ISO8601 datetime",
    "request_id": "UUID",
    "endpoint": "str",
    "method": "str",
    "status_code": "int",
    "latency_ms": "float",
    "user_id": "Optional[str]",
    "error": "Optional[str]",
}

MODEL_LOG_SCHEMA: Dict[str, str] = {
    "timestamp": "ISO8601 datetime",
    "request_id": "UUID",
    "model_name": "str",
    "prompt": "str",
    "response": "str",
    "tokens_used": "int",
    "latency_ms": "float",
}

ERROR_LOG_SCHEMA: Dict[str, str] = {
    "timestamp": "ISO8601 datetime",
    "request_id": "UUID",
    "error_type": "str",
    "error_message": "str",
    "stack_trace": "Optional[str]",
}

AUDIT_LOG_SCHEMA: Dict[str, str] = {
    "timestamp": "ISO8601 datetime",
    "user_id": "str",
    "action": "str",
    "resource": "str",
    "details": "Optional[dict]",
}

def log_api_call(**kwargs) -> None:
    """Log an API call using the :data:`API_LOG_SCHEMA`."""
    record = {k: kwargs.get(k) for k in API_LOG_SCHEMA}
    BASE_LOGGER.bind(**record).info("API_CALL")

def log_model_output(**kwargs) -> None:
    """Log model inference details."""
    record = {k: kwargs.get(k) for k in MODEL_LOG_SCHEMA}
    BASE_LOGGER.bind(**record).debug("MODEL_OUTPUT")

def log_error(**kwargs) -> None:
    """Log an error event."""
    record = {k: kwargs.get(k) for k in ERROR_LOG_SCHEMA}
    BASE_LOGGER.bind(**record).error("ERROR_EVENT")

def log_audit(**kwargs) -> None:
    """Log an audit trail entry."""
    record = {k: kwargs.get(k) for k in AUDIT_LOG_SCHEMA}
    BASE_LOGGER.bind(**record).warning("AUDIT")

if __name__ == "__main__":
    import uuid
    from datetime import datetime
    sample_id = str(uuid.uuid4())
    log_api_call(
        timestamp=datetime.utcnow().isoformat(),
        request_id=sample_id,
        endpoint="/api/v1/score",
        method="POST",
        status_code=200,
        latency_ms=123.4,
        user_id="candidate_001",
    )
    log_audit(
        timestamp=datetime.utcnow().isoformat(),
        user_id="admin",
        action="create",
        resource="audit_log",
        details={"record_id": sample_id},
    )
    print("Sample logs emitted – check logs/ai_activity.log")
