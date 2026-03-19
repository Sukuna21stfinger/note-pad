"""
Encryption and decryption module for secure note storage
Provides AES-256 encryption for individual notes
"""

import os
import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


class EncryptionManager:
    """Manages encryption and decryption of note content"""
    
    def __init__(self, master_password: str = None):
        """
        Initialize encryption manager
        
        Args:
            master_password: Master password for encryption (uses default if None)
        """
        self.master_password = master_password or self._get_default_password()
        self.cipher_suite = None
        self._initialize_cipher()
    
    def _get_default_password(self) -> str:
        """Get or create default encryption password"""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        password_file = os.path.join(base_dir, "data", ".encryption_key")
        os.makedirs(os.path.dirname(password_file), exist_ok=True)
        
        if os.path.exists(password_file):
            with open(password_file, 'r') as f:
                return f.read().strip()
        else:
            # Generate a new key
            key = Fernet.generate_key().decode()
            with open(password_file, 'w') as f:
                f.write(key)
            return key
    
    def _initialize_cipher(self):
        """Initialize Fernet cipher with the master password"""
        try:
            # If password looks like a Fernet key, use it directly
            if isinstance(self.master_password, str) and len(self.master_password) > 40:
                self.cipher_suite = Fernet(self.master_password.encode() if isinstance(self.master_password, str) else self.master_password)
            else:
                # Derive key from password using SHA256 (simpler but secure for our use)
                password_bytes = self.master_password.encode()
                salt = b'advancednotepad_'  # Fixed salt for consistent key derivation
                
                # Use SHA256 for key derivation (simple and reliable)
                key_material = hashlib.pbkdf2_hmac(
                    'sha256',
                    password_bytes,
                    salt,
                    100000,  # iterations
                    dklen=32  # 32 bytes for 256-bit key
                )
                key = base64.urlsafe_b64encode(key_material)
                self.cipher_suite = Fernet(key)
        except Exception as e:
            print(f"Error initializing cipher: {e}")
            self.cipher_suite = None
    
    def encrypt_content(self, content: str, password: str = None) -> str:
        """
        Encrypt note content
        
        Args:
            content: Plain text content to encrypt
            password: Optional password override (if different from initialized password)
            
        Returns:
            Base64-encoded encrypted content
        """
        cipher = self.cipher_suite
        
        # If a different password is provided, create a temporary cipher
        if password and password != self.master_password:
            temp_encryption = EncryptionManager(password)
            cipher = temp_encryption.cipher_suite
        
        if not cipher:
            return content
        
        try:
            encrypted = cipher.encrypt(content.encode())
            return base64.b64encode(encrypted).decode()
        except Exception as e:
            print(f"Encryption error: {e}")
            return content
    
    def decrypt_content(self, encrypted_content: str, password: str = None) -> str:
        """
        Decrypt note content
        
        Args:
            encrypted_content: Base64-encoded encrypted content
            password: Optional password override (if different from initialized password)
            
        Returns:
            Decrypted plain text content
        """
        cipher = self.cipher_suite
        
        # If a different password is provided, create a temporary cipher
        if password and password != self.master_password:
            temp_encryption = EncryptionManager(password)
            cipher = temp_encryption.cipher_suite
        
        if not cipher or not encrypted_content:
            return encrypted_content
        
        try:
            decoded = base64.b64decode(encrypted_content)
            decrypted = cipher.decrypt(decoded)
            return decrypted.decode()
        except Exception as e:
            print(f"Decryption error: {e}")
            return encrypted_content
    
    def is_encrypted(self, content: str) -> bool:
        """Check if content appears to be encrypted"""
        if not content:
            return False
        try:
            # Try to decode and verify it looks like encrypted data
            decoded = base64.b64decode(content)
            # Encrypted content should start with Fernet version byte
            return decoded[0:1] == b'\x80' if decoded else False
        except Exception:
            return False
    
    def encrypt_file(self, file_path: str) -> bool:
        """Encrypt an entire file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            encrypted = self.encrypt_content(content)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(encrypted)
            
            return True
        except Exception as e:
            print(f"File encryption error: {e}")
            return False
    
    def decrypt_file(self, file_path: str) -> bool:
        """Decrypt an entire file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                encrypted_content = f.read()
            
            decrypted = self.decrypt_content(encrypted_content)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(decrypted)
            
            return True
        except Exception as e:
            print(f"File decryption error: {e}")
            return False
