"""
Error codes and enhanced error messages for Statebits
"""

from enum import Enum
from typing import Optional, Dict, Any


class ErrorCode(Enum):
    """Error codes for Statebits exceptions"""
    
    # General errors (1000-1099)
    UNKNOWN_ERROR = 1000
    INVALID_ARGUMENT = 1001
    INVALID_STATE = 1002
    INVALID_CONFIGURATION = 1003
    
    # Transition errors (1100-1199)
    TRANSITION_FAILED = 1100
    TRANSITION_VALIDATION_FAILED = 1101
    TRANSITION_TOO_SOON = 1102
    FROZEN_STATEBIT = 1103
    INVALID_CONFIDENCE = 1104
    
    # Integrity errors (1200-1299)
    INTEGRITY_CHECK_FAILED = 1200
    CHECKSUM_MISMATCH = 1201
    CORRUPTED_HISTORY = 1202
    
    # Merge errors (1300-1399)
    MERGE_FAILED = 1300
    MERGE_VALIDATION_FAILED = 1301
    INCOMPATIBLE_STATEBITS = 1302
    
    # Serialization errors (1400-1499)
    SERIALIZATION_FAILED = 1400
    DESERIALIZATION_FAILED = 1401
    INVALID_FORMAT = 1402
    FILE_NOT_FOUND = 1403
    
    # Validation errors (1500-1599)
    VALIDATION_FAILED = 1500
    MISSING_REQUIRED_FIELD = 1501
    INVALID_TYPE = 1502
    OUT_OF_RANGE = 1503
    
    # Network errors (1600-1699)
    NETWORK_ERROR = 1600
    NODE_NOT_FOUND = 1601
    CONNECTION_FAILED = 1602
    PROPAGATION_FAILED = 1603
    
    # Database errors (1700-1799)
    DATABASE_ERROR = 1700
    CONNECTION_ERROR = 1701
    QUERY_FAILED = 1702
    
    # API errors (1800-1899)
    API_ERROR = 1800
    REQUEST_FAILED = 1801
    AUTHENTICATION_FAILED = 1802
    RATE_LIMIT_EXCEEDED = 1803


ERROR_MESSAGES: Dict[ErrorCode, str] = {
    ErrorCode.UNKNOWN_ERROR: "An unknown error occurred",
    ErrorCode.INVALID_ARGUMENT: "Invalid argument provided: {details}",
    ErrorCode.INVALID_STATE: "Invalid state: {details}",
    ErrorCode.INVALID_CONFIGURATION: "Invalid configuration: {details}",
    
    ErrorCode.TRANSITION_FAILED: "State transition failed: {details}",
    ErrorCode.TRANSITION_VALIDATION_FAILED: "Transition validation failed: {details}",
    ErrorCode.TRANSITION_TOO_SOON: "Transition attempted too soon. Minimum interval: {threshold}s",
    ErrorCode.FROZEN_STATEBIT: "Cannot modify frozen Statebit: {identity}",
    ErrorCode.INVALID_CONFIDENCE: "Confidence must be between 0.0 and 1.0, got: {value}",
    
    ErrorCode.INTEGRITY_CHECK_FAILED: "Integrity check failed for Statebit: {identity}",
    ErrorCode.CHECKSUM_MISMATCH: "Checksum mismatch in transition: {transition_id}",
    ErrorCode.CORRUPTED_HISTORY: "Corrupted history detected in Statebit: {identity}",
    
    ErrorCode.MERGE_FAILED: "Failed to merge Statebits: {details}",
    ErrorCode.MERGE_VALIDATION_FAILED: "Merge validation failed: {details}",
    ErrorCode.INCOMPATIBLE_STATEBITS: "Cannot merge incompatible Statebits: {id1} and {id2}",
    
    ErrorCode.SERIALIZATION_FAILED: "Serialization failed: {details}",
    ErrorCode.DESERIALIZATION_FAILED: "Deserialization failed: {details}",
    ErrorCode.INVALID_FORMAT: "Invalid format: {format}. Expected: {expected}",
    ErrorCode.FILE_NOT_FOUND: "File not found: {filepath}",
    
    ErrorCode.VALIDATION_FAILED: "Validation failed: {details}",
    ErrorCode.MISSING_REQUIRED_FIELD: "Missing required field: {field}",
    ErrorCode.INVALID_TYPE: "Invalid type for {field}: expected {expected}, got {actual}",
    ErrorCode.OUT_OF_RANGE: "Value out of range for {field}: {value} (expected: {range})",
    
    ErrorCode.NETWORK_ERROR: "Network error: {details}",
    ErrorCode.NODE_NOT_FOUND: "Node not found in network: {node_id}",
    ErrorCode.CONNECTION_FAILED: "Failed to connect nodes: {from_id} -> {to_id}",
    ErrorCode.PROPAGATION_FAILED: "State propagation failed: {details}",
    
    ErrorCode.DATABASE_ERROR: "Database error: {details}",
    ErrorCode.CONNECTION_ERROR: "Database connection error: {details}",
    ErrorCode.QUERY_FAILED: "Database query failed: {query}",
    
    ErrorCode.API_ERROR: "API error: {details}",
    ErrorCode.REQUEST_FAILED: "API request failed: {url} - {status}",
    ErrorCode.AUTHENTICATION_FAILED: "Authentication failed: {details}",
    ErrorCode.RATE_LIMIT_EXCEEDED: "Rate limit exceeded. Retry after: {retry_after}s",
}


TROUBLESHOOTING_TIPS: Dict[ErrorCode, str] = {
    ErrorCode.TRANSITION_TOO_SOON: "Increase temporal_threshold or wait longer between transitions",
    ErrorCode.FROZEN_STATEBIT: "Call unfreeze() before attempting modifications",
    ErrorCode.INVALID_CONFIDENCE: "Use values between 0.0 and 1.0, or use ConfidenceLevel enum",
    ErrorCode.INTEGRITY_CHECK_FAILED: "Check for corrupted data or manual history modifications",
    ErrorCode.MERGE_VALIDATION_FAILED: "Ensure Statebits are compatible before merging",
    ErrorCode.SERIALIZATION_FAILED: "Check that all values are JSON-serializable",
    ErrorCode.FILE_NOT_FOUND: "Verify the file path and ensure the file exists",
    ErrorCode.INVALID_FORMAT: "Check the documentation for supported formats",
    ErrorCode.DATABASE_ERROR: "Verify database connection and permissions",
    ErrorCode.API_ERROR: "Check network connectivity and API credentials",
}


def format_error_message(code: ErrorCode, **kwargs) -> str:
    """Format error message with details"""
    template = ERROR_MESSAGES.get(code, ERROR_MESSAGES[ErrorCode.UNKNOWN_ERROR])
    try:
        message = template.format(**kwargs)
    except KeyError:
        message = template
    
    # Add error code
    full_message = f"[{code.name}:{code.value}] {message}"
    
    # Add troubleshooting tip if available
    if code in TROUBLESHOOTING_TIPS:
        full_message += f"\n💡 Tip: {TROUBLESHOOTING_TIPS[code]}"
    
    return full_message


class StatebitsError(Exception):
    """Base exception with error code support"""
    
    def __init__(self, code: ErrorCode, **kwargs):
        self.code = code
        self.details = kwargs
        message = format_error_message(code, **kwargs)
        super().__init__(message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary"""
        return {
            'error_code': self.code.value,
            'error_name': self.code.name,
            'message': str(self),
            'details': self.details
        }
