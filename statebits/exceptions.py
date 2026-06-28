# src/statebits/exceptions.py
"""
Custom exceptions for the Statebits library.
"""


class StatebitError(Exception):
    """Base exception for all Statebit-related errors"""
    pass


class TransitionError(StatebitError):
    """Exception raised when a state transition fails"""
    pass


class IntegrityError(StatebitError):
    """Exception raised when integrity verification fails"""
    pass


class MergeError(StatebitError):
    """Exception raised when merging Statebits fails"""
    pass


class SerializationError(StatebitError):
    """Exception raised when serialization/deserialization fails"""
    pass


class ValidationError(StatebitError):
    """Exception raised when validation fails"""
    pass 