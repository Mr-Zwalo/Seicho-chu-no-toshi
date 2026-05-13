"""
Encryption utilities for sensitive data storage.
Provides methods to encrypt/decrypt API credentials.
"""

from cryptography.fernet import Fernet
from pathlib import Path
import os
import base64


class CredentialEncryptor:
    """Handles encryption and decryption of API credentials."""

    def __init__(self, key_file: str = ".encryption_key"):
        """
        Initialize encryptor with encryption key.

        Args:
            key_file: Path to store/load the encryption key
        """
        self.key_file = Path(key_file)
        self.cipher = self._load_or_create_key()

    def _load_or_create_key(self) -> Fernet:
        """Load existing key or create a new one."""
        if self.key_file.exists():
            with open(self.key_file, "rb") as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            # Write with restricted permissions
            self.key_file.write_bytes(key)
            os.chmod(self.key_file, 0o600)  # Read/write for owner only

        return Fernet(key)

    def encrypt(self, data: str) -> str:
        """
        Encrypt sensitive data.

        Args:
            data: String to encrypt

        Returns:
            Encrypted string (base64 encoded)
        """
        encrypted = self.cipher.encrypt(data.encode())
        return base64.b64encode(encrypted).decode()

    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt sensitive data.

        Args:
            encrypted_data: Encrypted string (base64 encoded)

        Returns:
            Decrypted string
        """
        try:
            encrypted = base64.b64decode(encrypted_data.encode())
            decrypted = self.cipher.decrypt(encrypted)
            return decrypted.decode()
        except Exception as e:
            raise ValueError(f"Failed to decrypt data: {str(e)}")

    @staticmethod
    def is_encrypted(data: str) -> bool:
        """Check if data appears to be encrypted (base64)."""
        try:
            base64.b64decode(data)
            return len(data) > 20  # Simple heuristic
        except Exception:
            return False
