# """
# AES-256-GCM Encryption/Decryption Module

# Provides military-grade authenticated encryption using AES-256 in GCM mode.
# """

# import secrets
# from typing import Tuple, Optional
# from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# from cryptography.hazmat.backends import default_backend
# from dataclasses import dataclass
# from loguru import logger
# import base64


# @dataclass
# class EncryptedPayload:
#     """Container for encrypted data"""
#     ciphertext: bytes
#     nonce: bytes
#     tag: bytes  # GCM authentication tag (included in ciphertext)
#     metadata: dict
    
#     def to_bytes(self) -> bytes:
#         """Serialize to bytes for transmission"""
#         # Format: [nonce_len(2)][nonce][ciphertext]
#         nonce_len = len(self.nonce).to_bytes(2, 'big')
#         return nonce_len + self.nonce + self.ciphertext
    
#     @classmethod
#     def from_bytes(cls, data: bytes, metadata: Optional[dict] = None):
#         """Deserialize from bytes"""
#         nonce_len = int.from_bytes(data[:2], 'big')
#         nonce = data[2:2+nonce_len]
#         ciphertext = data[2+nonce_len:]
#         return cls(
#             ciphertext=ciphertext,
#             nonce=nonce,
#             tag=b'',  # Tag is included in ciphertext for GCM
#             metadata=metadata or {}
#         )
    
#     def to_base64(self) -> str:
#         """Encode to base64 string for easy transmission"""
#         return base64.b64encode(self.to_bytes()).decode('utf-8')
    
#     @classmethod
#     def from_base64(cls, b64_string: str, metadata: Optional[dict] = None):
#         """Decode from base64 string"""
#         data = base64.b64decode(b64_string)
#         return cls.from_bytes(data, metadata)


# class AESCrypto:
#     """
#     AES-256-GCM Encryption Handler
    
#     Features:
#     - 256-bit key length (maximum security)
#     - GCM mode (Galois/Counter Mode) for authenticated encryption
#     - Automatic nonce generation (96-bit recommended for GCM)
#     - Authentication tag for integrity verification
#     """
    
#     # Constants
#     KEY_SIZE = 32  # 256 bits
#     NONCE_SIZE = 12  # 96 bits (recommended for GCM)
#     TAG_SIZE = 16  # 128 bits
    
#     def __init__(self, key: Optional[bytes] = None):
#         """
#         Initialize AES-GCM cipher
        
#         Args:
#             key: 32-byte encryption key (if None, generates random key)
#         """
#         if key is None:
#             self.key = secrets.token_bytes(self.KEY_SIZE)
#             logger.warning("No key provided, generated random key")
#         else:
#             if len(key) != self.KEY_SIZE:
#                 raise ValueError(f"Key must be {self.KEY_SIZE} bytes, got {len(key)}")
#             self.key = key
        
#         # Initialize AESGCM cipher
#         self.cipher = AESGCM(self.key)
#         logger.debug("AES-256-GCM cipher initialized")
    
#     def generate_nonce(self) -> bytes:
#         """Generate cryptographically secure random nonce"""
#         return secrets.token_bytes(self.NONCE_SIZE)
    
#     def encrypt(
#         self, 
#         plaintext: bytes, 
#         associated_data: Optional[bytes] = None
#     ) -> EncryptedPayload:
#         """
#         Encrypt plaintext using AES-256-GCM
        
#         Args:
#             plaintext: Data to encrypt
#             associated_data: Additional authenticated data (not encrypted, but authenticated)
        
#         Returns:
#             EncryptedPayload with ciphertext, nonce, and authentication tag
#         """
#         # Generate unique nonce for this encryption
#         nonce = self.generate_nonce()
        
#         # Encrypt and authenticate
#         try:
#             # GCM mode automatically appends authentication tag to ciphertext
#             ciphertext = self.cipher.encrypt(nonce, plaintext, associated_data)
            
#             logger.debug(
#                 f"Encrypted {len(plaintext)} bytes → {len(ciphertext)} bytes "
#                 f"(includes {self.TAG_SIZE}-byte auth tag)"
#             )
            
#             return EncryptedPayload(
#                 ciphertext=ciphertext,  # Includes authentication tag
#                 nonce=nonce,
#                 tag=ciphertext[-self.TAG_SIZE:],  # Extract tag for reference
#                 metadata={
#                     'plaintext_size': len(plaintext),
#                     'ciphertext_size': len(ciphertext),
#                     'has_associated_data': associated_data is not None
#                 }
#             )
        
#         except Exception as e:
#             logger.error(f"Encryption failed: {e}")
#             raise
    
#     def decrypt(
#         self, 
#         payload: EncryptedPayload, 
#         associated_data: Optional[bytes] = None
#     ) -> bytes:
#         """
#         Decrypt ciphertext using AES-256-GCM
        
#         Args:
#             payload: EncryptedPayload to decrypt
#             associated_data: Must match the data used during encryption
        
#         Returns:
#             Decrypted plaintext
        
#         Raises:
#             cryptography.exceptions.InvalidTag: If authentication fails
#         """
#         try:
#             # GCM mode automatically verifies authentication tag
#             plaintext = self.cipher.decrypt(
#                 payload.nonce, 
#                 payload.ciphertext, 
#                 associated_data
#             )
            
#             logger.debug(
#                 f"Decrypted {len(payload.ciphertext)} bytes → {len(plaintext)} bytes"
#             )
            
#             return plaintext
        
#         except Exception as e:
#             logger.error(f"Decryption failed: {e}")
#             logger.error("Possible causes: wrong key, corrupted data, or tampered ciphertext")
#             raise
    
#     def encrypt_file(self, file_data: bytes, filename: str) -> EncryptedPayload:
#         """
#         Encrypt file data with metadata
        
#         Args:
#             file_data: File contents to encrypt
#             filename: Original filename (used as associated data)
        
#         Returns:
#             EncryptedPayload with encrypted file
#         """
#         # Use filename as associated authenticated data
#         associated_data = filename.encode('utf-8')
        
#         logger.info(f"Encrypting file: {filename} ({len(file_data)} bytes)")
        
#         payload = self.encrypt(file_data, associated_data)
#         payload.metadata['filename'] = filename
        
#         return payload
    
#     def decrypt_file(self, payload: EncryptedPayload) -> Tuple[bytes, str]:
#         """
#         Decrypt file data with metadata verification
        
#         Args:
#             payload: EncryptedPayload to decrypt
        
#         Returns:
#             Tuple of (file_data, filename)
#         """
#         filename = payload.metadata.get('filename', 'decrypted_file')
#         associated_data = filename.encode('utf-8')
        
#         logger.info(f"Decrypting file: {filename}")
        
#         file_data = self.decrypt(payload, associated_data)
        
#         return file_data, filename
    
#     @staticmethod
#     def derive_key_from_password(password: str, salt: bytes) -> bytes:
#         """
#         Derive encryption key from password (not used in this project)
        
#         Note: In this project, keys are derived from QKD + biometrics,
#         not from passwords. This method is provided for reference only.
#         """
#         from cryptography.hazmat.primitives import hashes
#         from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
        
#         kdf = PBKDF2HMAC(
#             algorithm=hashes.SHA256(),
#             length=AESCrypto.KEY_SIZE,
#             salt=salt,
#             iterations=600000,  # OWASP recommendation (2023)
#             backend=default_backend()
#         )
        
#         return kdf.derive(password.encode('utf-8'))


# def demonstrate_aes_gcm():
#     """Demonstration of AES-256-GCM encryption"""
    
#     print("\n" + "="*70)
#     print("AES-256-GCM ENCRYPTION DEMONSTRATION")
#     print("="*70)
    
#     # Generate key
#     key = secrets.token_bytes(32)
#     crypto = AESCrypto(key)
    
#     # Test 1: Basic encryption/decryption
#     print("\n🔒 Test 1: Basic Encryption/Decryption")
#     print("-" * 70)
#     message = b"This is a highly confidential message!"
#     print(f"Original: {message.decode('utf-8')}")
    
#     # Encrypt
#     payload = crypto.encrypt(message)
#     print(f"Encrypted: {payload.ciphertext.hex()[:64]}...")
#     print(f"Nonce: {payload.nonce.hex()}")
#     print(f"Auth Tag: {payload.tag.hex()}")
    
#     # Decrypt
#     decrypted = crypto.decrypt(payload)
#     print(f"Decrypted: {decrypted.decode('utf-8')}")
#     print(f"✓ Match: {message == decrypted}")
    
#     # Test 2: File encryption
#     print("\n\n📄 Test 2: File Encryption")
#     print("-" * 70)
#     file_content = b"SECRET DOCUMENT CONTENTS\n" * 100
#     filename = "top_secret.txt"
    
#     payload = crypto.encrypt_file(file_content, filename)
#     print(f"File: {filename}")
#     print(f"Original size: {len(file_content)} bytes")
#     print(f"Encrypted size: {len(payload.ciphertext)} bytes")
    
#     # Serialize for transmission
#     serialized = payload.to_base64()
#     print(f"Serialized (base64): {serialized[:64]}...")
    
#     # Deserialize and decrypt
#     received_payload = EncryptedPayload.from_base64(serialized, payload.metadata)
#     decrypted_file, decrypted_name = crypto.decrypt_file(received_payload)
#     print(f"✓ Decrypted file: {decrypted_name}")
#     print(f"✓ Content match: {file_content == decrypted_file}")
    
#     # Test 3: Tamper detection
#     print("\n\n⚠️  Test 3: Tamper Detection")
#     print("-" * 70)
#     tampered_payload = EncryptedPayload(
#         ciphertext=payload.ciphertext[:-1] + b'\x00',  # Tamper with last byte
#         nonce=payload.nonce,
#         tag=payload.tag,
#         metadata=payload.metadata
#     )
    
#     try:
#         crypto.decrypt(tampered_payload)
#         print("✗ FAILED: Tampered data was accepted!")
#     except Exception as e:
#         print(f"✓ SUCCESS: Tampering detected - {type(e).__name__}")
    
#     # Test 4: Wrong key detection
#     print("\n\n🔑 Test 4: Wrong Key Detection")
#     print("-" * 70)
#     wrong_key = secrets.token_bytes(32)
#     wrong_crypto = AESCrypto(wrong_key)
    
#     try:
#         wrong_crypto.decrypt(payload)
#         print("✗ FAILED: Wrong key was accepted!")
#     except Exception as e:
#         print(f"✓ SUCCESS: Wrong key detected - {type(e).__name__}")
    
#     print("\n" + "="*70)


# if __name__ == "__main__":
#     # Configure logger
#     logger.remove()
#     logger.add(
#         lambda msg: print(msg, end=""),
#         format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
#         colorize=True
#     )
    
#     demonstrate_aes_gcm()


"""
AES-256-GCM Encryption/Decryption Module - CORRECTED

Provides military-grade authenticated encryption using AES-256 in GCM mode.
Fixed serialization format and tag handling.
"""

import secrets
import struct
from typing import Optional
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from dataclasses import dataclass
from loguru import logger
import base64


@dataclass
class EncryptedPayload:
    """
    Container for encrypted data - CORRECTED FORMAT
    
    Format: [version(1)][nonce_len(1)][tag_len(1)][nonce(n)][tag(16)][ciphertext(n)]
    """
    ciphertext: bytes
    nonce: bytes
    tag: bytes
    metadata: dict
    
    def to_bytes(self) -> bytes:
        """
        Serialize to bytes for transmission - CORRECTED
        
        Format:
        - 1 byte: version (0x01)
        - 1 byte: nonce length
        - 1 byte: tag length (always 16 for GCM)
        - nonce bytes
        - tag bytes (16 bytes)
        - ciphertext (excluding tag, since we store it separately)
        """
        version = b'\x01'
        nonce_len = len(self.nonce).to_bytes(1, 'big')
        tag_len = len(self.tag).to_bytes(1, 'big')
        
        return version + nonce_len + tag_len + self.nonce + self.tag + self.ciphertext
    
    @classmethod
    def from_bytes(cls, data: bytes, metadata: Optional[dict] = None):
        """
        Deserialize from bytes - CORRECTED
        
        Args:
            data: Serialized payload bytes
            metadata: Optional metadata dictionary
        """
        if len(data) < 3:
            raise ValueError("Invalid payload: too short")
        
        version = data[0]
        if version != 1:
            raise ValueError(f"Unsupported payload version: {version}")
        
        nonce_len = data[1]
        tag_len = data[2]
        
        header_len = 3
        nonce_start = header_len
        nonce_end = nonce_start + nonce_len
        tag_start = nonce_end
        tag_end = tag_start + tag_len
        ciphertext_start = tag_end
        
        if len(data) < ciphertext_start:
            raise ValueError("Invalid payload: truncated header")
        
        nonce = data[nonce_start:nonce_end]
        tag = data[tag_start:tag_end]
        ciphertext = data[ciphertext_start:]
        
        return cls(
            ciphertext=ciphertext,
            nonce=nonce,
            tag=tag,
            metadata=metadata or {}
        )
    
    def to_base64(self) -> str:
        """Encode to base64 string for easy transmission"""
        return base64.b64encode(self.to_bytes()).decode('utf-8')
    
    @classmethod
    def from_base64(cls, b64_string: str, metadata: Optional[dict] = None):
        """Decode from base64 string"""
        data = base64.b64decode(b64_string)
        return cls.from_bytes(data, metadata)


class AESCrypto:
    """
    AES-256-GCM Encryption Handler - CORRECTED
    
    Features:
    - 256-bit key length (maximum security)
    - GCM mode (Galois/Counter Mode) for authenticated encryption
    - Automatic nonce generation (96-bit recommended for GCM)
    - Proper separation of tag and ciphertext for serialization
    """
    
    # Constants
    KEY_SIZE = 32  # 256 bits
    NONCE_SIZE = 12  # 96 bits (recommended for GCM)
    TAG_SIZE = 16  # 128 bits (AESGCM always uses 16 bytes)
    
    def __init__(self, key: Optional[bytes] = None):
        """
        Initialize AES-GCM cipher
        
        Args:
            key: 32-byte encryption key (if None, generates random key)
        """
        if key is None:
            self.key = secrets.token_bytes(self.KEY_SIZE)
            logger.warning("No key provided, generated random key")
        else:
            if len(key) != self.KEY_SIZE:
                raise ValueError(f"Key must be {self.KEY_SIZE} bytes, got {len(key)}")
            self.key = key
        
        # Initialize AESGCM cipher
        self.cipher = AESGCM(self.key)
        logger.debug("AES-256-GCM cipher initialized")
    
    def generate_nonce(self) -> bytes:
        """Generate cryptographically secure random nonce"""
        return secrets.token_bytes(self.NONCE_SIZE)
    
    def encrypt(
        self, 
        plaintext: bytes, 
        associated_data: Optional[bytes] = None
    ) -> EncryptedPayload:
        """
        Encrypt plaintext using AES-256-GCM - CORRECTED
        
        Args:
            plaintext: Data to encrypt
            associated_data: Additional authenticated data (not encrypted, but authenticated)
        
        Returns:
            EncryptedPayload with ciphertext, nonce, and authentication tag
        """
        # Generate unique nonce for this encryption
        nonce = self.generate_nonce()
        
        try:
            # AESGCM.encrypt returns ciphertext + tag (tag is last 16 bytes)
            ciphertext_with_tag = self.cipher.encrypt(nonce, plaintext, associated_data)
            
            # CORRECTED: Properly separate ciphertext and tag
            # AESGCM appends 16-byte tag to ciphertext
            ciphertext = ciphertext_with_tag[:-self.TAG_SIZE]
            tag = ciphertext_with_tag[-self.TAG_SIZE:]
            
            logger.debug(
                f"Encrypted {len(plaintext)} bytes → {len(ciphertext)} bytes "
                f"(tag: {len(tag)} bytes)"
            )
            
            return EncryptedPayload(
                ciphertext=ciphertext,
                nonce=nonce,
                tag=tag,
                metadata={
                    'plaintext_size': len(plaintext),
                    'ciphertext_size': len(ciphertext),
                    'has_associated_data': associated_data is not None
                }
            )
        
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt(
        self, 
        payload: EncryptedPayload, 
        associated_data: Optional[bytes] = None
    ) -> bytes:
        """
        Decrypt ciphertext using AES-256-GCM - CORRECTED
        
        Args:
            payload: EncryptedPayload to decrypt
            associated_data: Must match the data used during encryption
        
        Returns:
            Decrypted plaintext
        
        Raises:
            InvalidTag: If authentication fails
        """
        try:
            # CORRECTED: Reconstruct ciphertext + tag for AESGCM
            ciphertext_with_tag = payload.ciphertext + payload.tag
            
            # AESGCM.decrypt automatically verifies the tag
            plaintext = self.cipher.decrypt(
                payload.nonce, 
                ciphertext_with_tag, 
                associated_data
            )
            
            logger.debug(
                f"Decrypted {len(ciphertext_with_tag)} bytes → {len(plaintext)} bytes"
            )
            
            return plaintext
        
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            logger.error("Possible causes: wrong key, corrupted data, or tampered ciphertext")
            raise
    
    def encrypt_file(self, file_data: bytes, filename: str) -> EncryptedPayload:
        """
        Encrypt file data with metadata
        
        Args:
            file_data: File contents to encrypt
            filename: Original filename (used as associated data)
        
        Returns:
            EncryptedPayload with encrypted file
        """
        # Use filename as associated authenticated data
        associated_data = filename.encode('utf-8')
        
        logger.info(f"Encrypting file: {filename} ({len(file_data)} bytes)")
        
        payload = self.encrypt(file_data, associated_data)
        payload.metadata['filename'] = filename
        
        return payload
    
    def decrypt_file(self, payload: EncryptedPayload) -> tuple[bytes, str]:
        """
        Decrypt file data with metadata verification
        
        Args:
            payload: EncryptedPayload to decrypt
        
        Returns:
            Tuple of (file_data, filename)
        """
        filename = payload.metadata.get('filename', 'decrypted_file')
        associated_data = filename.encode('utf-8')
        
        logger.info(f"Decrypting file: {filename}")
        
        file_data = self.decrypt(payload, associated_data)
        
        return file_data, filename