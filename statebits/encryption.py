# statebits/encryption.py
"""
Encryption support for sensitive state data.
"""

import os
import json
import base64
from typing import Any, Optional, List

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    _has_cryptography = True
except ImportError:
    _has_cryptography = False

from .async_support import AsyncStatebit
from .exceptions import StatebitError


class EncryptionError(StatebitError):
    """Encryption/decryption errors"""
    pass


class EncryptionManager:
    """Manages encryption and decryption of state data"""
    
    def __init__(
        self,
        key: Optional[bytes] = None,
        key_derivation_password: Optional[str] = None,
        algorithm: str = "AES-256-GCM"
    ):
        if not _has_cryptography:
            raise ImportError("cryptography is required. Install with: pip install cryptography")
        
        if algorithm != "AES-256-GCM":
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        # Derive or use provided key
        if key:
            self._key = key
        elif key_derivation_password:
            self._key = self._derive_key(key_derivation_password)
        else:
            raise ValueError("Either key or key_derivation_password must be provided")
        
        self._cipher = AESGCM(self._key)
    
    def _derive_key(self, password: str, salt: Optional[bytes] = None) -> bytes:
        """Derive encryption key from password"""
        if salt is None:
            salt = b"statebits_default_salt"  # In production, use random salt
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,  # 256 bits for AES-256
            salt=salt,
            iterations=100000,
        )
        return kdf.derive(password.encode())
    
    def encrypt(self, plaintext: bytes) -> bytes:
        """
        Encrypt data using AES-256-GCM.
        
        Returns: nonce + ciphertext + tag
        """
        nonce = os.urandom(12)  # 96-bit nonce for GCM
        ciphertext = self._cipher.encrypt(nonce, plaintext, None)
        return nonce + ciphertext
    
    def decrypt(self, ciphertext: bytes) -> bytes:
        """Decrypt data"""
        nonce = ciphertext[:12]
        actual_ciphertext = ciphertext[12:]
        
        try:
            plaintext = self._cipher.decrypt(nonce, actual_ciphertext, None)
            return plaintext
        except Exception as e:
            raise EncryptionError(f"Decryption failed: {e}")
    
    def encrypt_value(self, value: Any) -> str:
        """Encrypt a Python value (serializes to JSON first)"""
        json_str = json.dumps(value, default=str)
        encrypted = self.encrypt(json_str.encode())
        return base64.b64encode(encrypted).decode()
    
    def decrypt_value(self, encrypted: str) -> Any:
        """Decrypt and deserialize a value"""
        encrypted_bytes = base64.b64decode(encrypted)
        decrypted = self.decrypt(encrypted_bytes)
        return json.loads(decrypted.decode())
    
    def rotate_key(self, new_key: bytes) -> None:
        """Rotate encryption key"""
        self._key = new_key
        self._cipher = AESGCM(new_key)


class EncryptedStatebit(AsyncStatebit):
    """Statebit with automatic encryption"""
    
    def __init__(
        self,
        *args,
        encryption_manager: EncryptionManager,
        encrypt_fields: Optional[List[str]] = None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)
        self.encryption_manager = encryption_manager
        self.encrypt_fields = encrypt_fields  # None = encrypt all
        self._encrypted = True
    
    async def transition(self, new_value: Any, *args, **kwargs):
        """Transition with automatic encryption"""
        # Encrypt value before storing
        if self._should_encrypt(new_value):
            encrypted_value = self.encryption_manager.encrypt_value(new_value)
            kwargs['metadata'] = kwargs.get('metadata', {})
            kwargs['metadata']['encrypted'] = True
            return await super().transition(encrypted_value, *args, **kwargs)
        else:
            return await super().transition(new_value, *args, **kwargs)
    
    def get_value(self) -> Any:
        """Get decrypted value"""
        if self._is_encrypted_value(self.value):
            return self.encryption_manager.decrypt_value(self.value)
        return self.value
    
    def _should_encrypt(self, value: Any) -> bool:
        """Determine if value should be encrypted"""
        if self.encrypt_fields is None:
            return True  # Encrypt everything
        
        # Field-level encryption logic would go here
        return True
    
    def _is_encrypted_value(self, value: Any) -> bool:
        """Check if value is encrypted"""
        if isinstance(value, str):
            try:
                base64.b64decode(value)
                return True
            except Exception:
                return False
        return False


__all__ = [
    'EncryptionManager',
    'EncryptedStatebit',
    'EncryptionError',
]
