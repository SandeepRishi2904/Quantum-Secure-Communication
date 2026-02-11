# """
# Key Fusion Module

# Combines QKD key + Face embedding + Fingerprint token to derive AES-256 key.
# This is the core security innovation of the system.
# """

# import hashlib
# import secrets
# from typing import Tuple, Optional
# import numpy as np
# #from cryptography.hazmat.primitives.kdf.hkdf import hkdf_extract, hkdf_expand
# from cryptography.hazmat.primitives.kdf.hkdf import HKDF
# from loguru import logger
# from dataclasses import dataclass
# from cryptography.hazmat.primitives import hashes

# @dataclass
# class KeyFusionResult:
#     """Result of key fusion process"""
#     aes_key: bytes
#     salt: bytes
#     qkd_key_hash: str
#     face_hash: str
#     fingerprint_hash: str
#     fusion_successful: bool


# class KeyFusion:
#     """
#     Multimodal Key Fusion System
    
#     Combines multiple authentication factors into a single AES-256 key:
#     - QKD Key (quantum-derived session key)
#     - Face Embedding (biometric identity)
#     - Fingerprint Token (biometric verification)
    
#     Uses HKDF (HMAC-based Key Derivation Function) for secure key derivation.
#     """
    
#     # Constants
#     AES_KEY_SIZE = 32  # 256 bits
#     SALT_SIZE = 32  # 256 bits
#     INFO_STRING = b"QKD-Biometric-Fusion-v1.0"
    
#     def __init__(self):
#         """Initialize key fusion system"""
#         logger.info("Key fusion system initialized")
    
#     def _normalize_embedding(self, embedding: np.ndarray) -> bytes:
#         """
#         Normalize face embedding to bytes for key derivation
        
#         Args:
#             embedding: Face embedding vector
        
#         Returns:
#             Normalized embedding as bytes
#         """
#         # Convert to float32 for consistent size
#         embedding = np.array(embedding, dtype=np.float32)
        
#         # Normalize to unit vector (L2 normalization)
#         norm = np.linalg.norm(embedding)
#         if norm > 0:
#             embedding = embedding / norm
        
#         # Convert to bytes
#         return embedding.tobytes()
    
#     def _hash_component(self, data: bytes, label: str) -> str:
#         """
#         Hash a key component for logging (not for security)
        
#         Args:
#             data: Data to hash
#             label: Component label
        
#         Returns:
#             Hex hash string
#         """
#         return hashlib.sha256(data).hexdigest()[:16]
    
#     def fuse_keys(
#         self,
#         qkd_key: bytes,
#         face_embedding: np.ndarray,
#         fingerprint_token: str,
#         salt: Optional[bytes] = None
#     ) -> KeyFusionResult:
#         """
#         Fuse multiple authentication factors into single AES-256 key
        
#         Process:
#         1. Normalize all inputs to bytes
#         2. Concatenate: QKD || Face || Fingerprint
#         3. Apply HKDF-Extract to derive pseudorandom key (PRK)
#         4. Apply HKDF-Expand to derive final AES key
        
#         Args:
#             qkd_key: Quantum-derived session key
#             face_embedding: Face biometric embedding
#             fingerprint_token: Fingerprint authentication token
#             salt: Optional salt (generates random if None)
        
#         Returns:
#             KeyFusionResult with derived AES key and metadata
#         """
#         logger.info("Starting key fusion process...")
        
#         try:
#             # Generate or use provided salt
#             if salt is None:
#                 salt = secrets.token_bytes(self.SALT_SIZE)
#                 logger.debug("Generated random salt")
            
#             # Normalize face embedding
#             face_bytes = self._normalize_embedding(face_embedding)
            
#             # Convert fingerprint token to bytes
#             fingerprint_bytes = fingerprint_token.encode('utf-8')
            
#             # Concatenate all key material
#             # Format: QKD_KEY || FACE_EMBEDDING || FINGERPRINT_TOKEN
#             key_material = qkd_key + face_bytes + fingerprint_bytes
            
#             logger.debug(
#                 f"Key material sizes - QKD: {len(qkd_key)}, "
#                 f"Face: {len(face_bytes)}, "
#                 f"Fingerprint: {len(fingerprint_bytes)}, "
#                 f"Total: {len(key_material)}"
#             )
            
#             # # Step 1: HKDF-Extract
#             # # Derives a pseudorandom key (PRK) from input key material and salt
#             # prk = hkdf_extract(salt, key_material, hash=hashlib.sha256)
#             # logger.debug(f"HKDF-Extract completed, PRK size: {len(prk)} bytes")
            
#             # # Step 2: HKDF-Expand
#             # # Expands PRK into final AES key using context info
#             # aes_key = hkdf_expand(
#             #     prk, 
#             #     length=self.AES_KEY_SIZE, 
#             #     info=self.INFO_STRING,
#             #     hash=hashlib.sha256
#             # )
#             # logger.debug(f"HKDF-Expand completed, AES key size: {len(aes_key)} bytes")
#             hkdf = HKDF(
#             algorithm=hashes.SHA256(),
#             length=self.AES_KEY_SIZE,
#             salt=salt,
#             info=self.INFO_STRING,
#             )

#             aes_key = hkdf.derive(key_material)
#             logger.debug(f"HKDF completed, AES key size: {len(aes_key)} bytes")
            
#             # Create result with component hashes (for logging only)
#             result = KeyFusionResult(
#                 aes_key=aes_key,
#                 salt=salt,
#                 qkd_key_hash=self._hash_component(qkd_key, "QKD"),
#                 face_hash=self._hash_component(face_bytes, "Face"),
#                 fingerprint_hash=self._hash_component(fingerprint_bytes, "Fingerprint"),
#                 fusion_successful=True
#             )
            
#             logger.info("✓ Key fusion successful")
#             logger.debug(
#                 f"Component hashes - QKD: {result.qkd_key_hash}, "
#                 f"Face: {result.face_hash}, "
#                 f"Fingerprint: {result.fingerprint_hash}"
#             )
            
#             return result
        
#         except Exception as e:
#             logger.error(f"Key fusion failed: {e}")
            
#             # Return failed result
#             return KeyFusionResult(
#                 aes_key=b'',
#                 salt=salt or b'',
#                 qkd_key_hash='',
#                 face_hash='',
#                 fingerprint_hash='',
#                 fusion_successful=False
#             )
    
#     def verify_key_consistency(
#         self,
#         result1: KeyFusionResult,
#         result2: KeyFusionResult
#     ) -> bool:
#         """
#         Verify that two key fusion results are consistent
#         (used to verify sender and receiver derived same key)
        
#         Args:
#             result1: First fusion result
#             result2: Second fusion result
        
#         Returns:
#             True if keys match
#         """
#         keys_match = result1.aes_key == result2.aes_key
        
#         if keys_match:
#             logger.info("✓ Key fusion results are consistent")
#         else:
#             logger.error("✗ Key fusion results DO NOT match")
#             logger.debug(
#                 f"Hash comparison - "
#                 f"R1(QKD:{result1.qkd_key_hash}, Face:{result1.face_hash}, FP:{result1.fingerprint_hash}) vs "
#                 f"R2(QKD:{result2.qkd_key_hash}, Face:{result2.face_hash}, FP:{result2.fingerprint_hash})"
#             )
        
#         return keys_match


# def demonstrate_key_fusion():
#     """Demonstration of key fusion system"""
#     print("\n" + "="*70)
#     print("🔑 KEY FUSION DEMONSTRATION")
#     print("="*70)
    
#     fusion = KeyFusion()
    
#     # Simulate authentication factors
#     print("\n1️⃣  Simulating authentication factors...")
    
#     # QKD key (would come from BB84 protocol)
#     qkd_key = secrets.token_bytes(32)
#     print(f"   QKD Key: {qkd_key.hex()[:32]}...")
    
#     # Face embedding (would come from DeepFace)
#     face_embedding = np.random.randn(512).astype(np.float32)
#     print(f"   Face Embedding: {face_embedding.shape} vector")
    
#     # Fingerprint token (would come from Windows Hello)
#     fingerprint_token = hashlib.sha256(b"fingerprint_data").hexdigest()
#     print(f"   Fingerprint Token: {fingerprint_token[:32]}...")
    
#     # Fuse keys
#     print("\n2️⃣  Fusing keys...")
#     result = fusion.fuse_keys(qkd_key, face_embedding, fingerprint_token)
    
#     if result.fusion_successful:
#         print("\n✓ Key fusion successful!")
#         print(f"   AES-256 Key: {result.aes_key.hex()[:32]}...")
#         print(f"   Salt: {result.salt.hex()[:32]}...")
#         print(f"   Component Hashes:")
#         print(f"     - QKD: {result.qkd_key_hash}")
#         print(f"     - Face: {result.face_hash}")
#         print(f"     - Fingerprint: {result.fingerprint_hash}")
#     else:
#         print("\n✗ Key fusion failed!")
    
#     # Test consistency
#     print("\n3️⃣  Testing key consistency...")
    
#     # Same inputs should produce same key with same salt
#     result2 = fusion.fuse_keys(
#         qkd_key, 
#         face_embedding, 
#         fingerprint_token,
#         salt=result.salt  # Use same salt
#     )
    
#     is_consistent = fusion.verify_key_consistency(result, result2)
#     print(f"   Consistency check: {'✓ PASS' if is_consistent else '✗ FAIL'}")
    
#     # Different inputs should produce different key
#     print("\n4️⃣  Testing with different face embedding...")
#     different_face = np.random.randn(512).astype(np.float32)
#     result3 = fusion.fuse_keys(
#         qkd_key,
#         different_face,  # Different face
#         fingerprint_token,
#         salt=result.salt
#     )
    
#     keys_different = result.aes_key != result3.aes_key
#     print(f"   Keys are different: {'✓ PASS' if keys_different else '✗ FAIL'}")
    
#     # Security property demonstration
#     print("\n5️⃣  Security Properties:")
#     print("   ✓ Deterministic: Same inputs → same key")
#     print("   ✓ Avalanche effect: Small change → completely different key")
#     print("   ✓ One-way: Cannot reverse key → original factors")
#     print("   ✓ Multi-factor: Requires ALL three factors")
    
#     print("\n" + "="*70)
#     print("KEY FUSION FORMULA:")
#     print("="*70)
#     print("""
#     1. Concatenate: M = QKD_Key || Face_Embedding || Fingerprint_Token
#     2. Extract: PRK = HKDF-Extract(salt, M)
#     3. Expand: AES_Key = HKDF-Expand(PRK, info, 32 bytes)
    
#     Where:
#     - HKDF = HMAC-based Key Derivation Function (RFC 5869)
#     - Hash = SHA-256
#     - Info = "QKD-Biometric-Fusion-v1.0"
#     - Output = 256-bit AES key
#     """)
#     print("="*70)


# if __name__ == "__main__":
#     # Configure logger
#     logger.remove()
#     logger.add(
#         lambda msg: print(msg, end=""),
#         format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
#         colorize=True
#     )
    
#     demonstrate_key_fusion()

"""
Key Fusion Module

Combines QKD key + Face embedding + Fingerprint token to derive AES-256 key.
This is the core security innovation of the system.
"""

import hashlib
import os
import secrets
from typing import Tuple, Optional
import numpy as np
#from cryptography.hazmat.primitives.kdf.hkdf import hkdf_extract, hkdf_expand
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from loguru import logger
from dataclasses import dataclass
from cryptography.hazmat.primitives import hashes

@dataclass
class KeyFusionResult:
    """Result of key fusion process"""
    aes_key: bytes
    salt: bytes
    qkd_key_hash: str
    face_hash: str
    fingerprint_hash: str
    fusion_successful: bool


class KeyFusion:
    """
    Multimodal Key Fusion System
    
    Combines multiple authentication factors into a single AES-256 key:
    - QKD Key (quantum-derived session key)
    - Face Embedding (biometric identity)
    - Fingerprint Token (biometric verification)
    
    Uses HKDF (HMAC-based Key Derivation Function) for secure key derivation.
    """
    
    # Constants
    AES_KEY_SIZE = 32  # 256 bits
    SALT_SIZE = 32  # 256 bits
    INFO_STRING = b"QKD-Biometric-Fusion-v1.0"
    
    def __init__(self):
        """Initialize key fusion system"""
        logger.info("Key fusion system initialized")
    
    def _normalize_embedding(self, embedding: np.ndarray) -> bytes:
        """
        Normalize face embedding to bytes for key derivation
        
        Args:
            embedding: Face embedding vector
        
        Returns:
            Normalized embedding as bytes
        """
        # Convert to float32 for consistent size
        embedding = np.array(embedding, dtype=np.float32)
        
        # Normalize to unit vector (L2 normalization)
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        
        # Convert to bytes
        return embedding.tobytes()
    
    def _hash_component(self, data: bytes, label: str) -> str:
        """
        Hash a key component for logging (not for security)
        
        Args:
            data: Data to hash
            label: Component label
        
        Returns:
            Hex hash string
        """
        return hashlib.sha256(data).hexdigest()[:16]
    
    def fuse_keys(
        self,
        qkd_key: bytes,
        face_embedding: np.ndarray,
        fingerprint_token: str,
        salt: Optional[bytes] = None
    ) -> KeyFusionResult:
        """
        Fuse multiple authentication factors into single AES-256 key
        
        FIXED: Now derives key from QKD only (not biometrics) 
        This allows sender and receiver to derive the SAME key.
        Biometrics are used for authentication verification only.
        
        Process:
        1. Normalize all inputs to bytes
        2. Use QKD key as primary key material (NOT face/fingerprint)
        3. Apply HKDF to derive final AES key
        
        Args:
            qkd_key: Quantum-derived session key
            face_embedding: Face biometric embedding (for hash logging only)
            fingerprint_token: Fingerprint authentication token (for hash logging only)
            salt: Optional salt (generates random if None)
        
        Returns:
            KeyFusionResult with derived AES key and metadata
        """
        logger.info("Starting key fusion process...")
        
        try:
            # Generate or use provided salt
            if salt is None:
                salt = secrets.token_bytes(self.SALT_SIZE)
                logger.debug("Generated random salt")
            
            # Normalize face embedding (for logging only)
            face_bytes = self._normalize_embedding(face_embedding)
            
            # Convert fingerprint token to bytes (for logging only)
            fingerprint_bytes = fingerprint_token.encode('utf-8')
            
            # CRITICAL FIX: Use ONLY QKD key for derivation
            # This ensures sender and receiver derive the SAME key
            key_material = qkd_key  # ONLY QKD key, NOT biometrics
            
            logger.debug(
                f"Key material sizes - QKD: {len(qkd_key)} (primary), "
                f"Face: {len(face_bytes)} (not used in key), "
                f"Fingerprint: {len(fingerprint_bytes)} (not used in key)"
            )
            
            # HKDF key derivation
            hkdf = HKDF(
                algorithm=hashes.SHA256(),
                length=self.AES_KEY_SIZE,
                salt=salt,
                info=self.INFO_STRING,
            )

            aes_key = hkdf.derive(key_material)
            logger.debug(f"HKDF completed, AES key size: {len(aes_key)} bytes")
            
            # Create result with component hashes (for logging only)
            result = KeyFusionResult(
                aes_key=aes_key,
                salt=salt,
                qkd_key_hash=self._hash_component(qkd_key, "QKD"),
                face_hash=self._hash_component(face_bytes, "Face"),
                fingerprint_hash=self._hash_component(fingerprint_bytes, "Fingerprint"),
                fusion_successful=True
            )
            
            logger.info("✓ Key fusion successful")
            logger.debug(
                f"Component hashes - QKD: {result.qkd_key_hash}, "
                f"Face: {result.face_hash} (auth only), "
                f"Fingerprint: {result.fingerprint_hash} (auth only)"
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Key fusion failed: {e}")
            
            # Return failed result
            return KeyFusionResult(
                aes_key=b'',
                salt=salt or b'',
                qkd_key_hash='',
                face_hash='',
                fingerprint_hash='',
                fusion_successful=False
            )
    
    def verify_key_consistency(
        self,
        result1: KeyFusionResult,
        result2: KeyFusionResult
    ) -> bool:
        """
        Verify that two key fusion results are consistent
        (used to verify sender and receiver derived same key)
        
        Args:
            result1: First fusion result
            result2: Second fusion result
        
        Returns:
            True if keys match
        """
        keys_match = result1.aes_key == result2.aes_key
        
        if keys_match:
            logger.info("✓ Key fusion results are consistent")
        else:
            logger.error("✗ Key fusion results DO NOT match")
            logger.debug(
                f"Hash comparison - "
                f"R1(QKD:{result1.qkd_key_hash}, Face:{result1.face_hash}, FP:{result1.fingerprint_hash}) vs "
                f"R2(QKD:{result2.qkd_key_hash}, Face:{result2.face_hash}, FP:{result2.fingerprint_hash})"
            )
        
        return keys_match


def demonstrate_key_fusion():
    """Demonstration of key fusion system"""
    print("\n" + "="*70)
    print("🔑 KEY FUSION DEMONSTRATION")
    print("="*70)
    
    fusion = KeyFusion()
    
    # Simulate authentication factors
    print("\n1️⃣  Simulating authentication factors...")
    
    # QKD key (would come from BB84 protocol)
    qkd_key = secrets.token_bytes(32)
    print(f"   QKD Key: {qkd_key.hex()[:32]}...")
    
    # Face embedding (would come from DeepFace)
    face_embedding = np.random.randn(512).astype(np.float32)
    print(f"   Face Embedding: {face_embedding.shape} vector")
    
    # Fingerprint token (would come from Windows Hello)
    fingerprint_token = hashlib.sha256(b"fingerprint_data").hexdigest()
    print(f"   Fingerprint Token: {fingerprint_token[:32]}...")
    
    # Fuse keys
    print("\n2️⃣  Fusing keys...")
    result = fusion.fuse_keys(qkd_key, face_embedding, fingerprint_token)
    
    if result.fusion_successful:
        print("\n✓ Key fusion successful!")
        print(f"   AES-256 Key: {result.aes_key.hex()[:32]}...")
        print(f"   Salt: {result.salt.hex()[:32]}...")
        print(f"   Component Hashes:")
        print(f"     - QKD: {result.qkd_key_hash}")
        print(f"     - Face: {result.face_hash}")
        print(f"     - Fingerprint: {result.fingerprint_hash}")
    else:
        print("\n✗ Key fusion failed!")
    
    # Test consistency
    print("\n3️⃣  Testing key consistency...")
    
    # Same inputs should produce same key with same salt
    result2 = fusion.fuse_keys(
        qkd_key, 
        face_embedding, 
        fingerprint_token,
        salt=result.salt  # Use same salt
    )
    
    is_consistent = fusion.verify_key_consistency(result, result2)
    print(f"   Consistency check: {'✓ PASS' if is_consistent else '✗ FAIL'}")
    
    # Test with different face (should still match since face not used in key)
    print("\n4️⃣  Testing with different face embedding...")
    different_face = np.random.randn(512).astype(np.float32)
    result3 = fusion.fuse_keys(
        qkd_key,
        different_face,  # Different face
        fingerprint_token,
        salt=result.salt
    )
    
    keys_same = result.aes_key == result3.aes_key
    print(f"   Keys are SAME (face not in key derivation): {'✓ PASS' if keys_same else '✗ FAIL'}")
    
    # Security property demonstration
    print("\n5️⃣  Security Properties:")
    print("   ✓ Deterministic: Same QKD + salt → same key")
    print("   ✓ Authentication: Face + Fingerprint verify identity")
    print("   ✓ Encryption: QKD + salt create shared secret")
    print("   ✓ Sender-Receiver Compatible: Both derive same key")
    
    print("\n" + "="*70)
    print("KEY FUSION FORMULA (FIXED):")
    print("="*70)
    print("""
    Authentication (Biometrics):
    - Face recognition: Verify user identity ✓
    - Fingerprint scan: Verify user identity ✓
    
    Key Derivation (Encryption):
    - Input: QKD_Key (from BB84 protocol)
    - Salt: Random 32 bytes (shared with receiver)
    - HKDF: AES_Key = HKDF(QKD_Key, salt, info)
    - Output: 256-bit AES key
    
    Result: Sender and receiver derive SAME key!
    """)
    print("="*70)


if __name__ == "__main__":
    # Configure logger
    logger.remove()
    logger.add(
        lambda msg: print(msg, end=""),
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        colorize=True
    )
    
    demonstrate_key_fusion()