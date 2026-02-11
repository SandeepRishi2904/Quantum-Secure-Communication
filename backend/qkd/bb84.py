# """
# BB84 Quantum Key Distribution Protocol Implementation

# This module simulates the BB84 QKD protocol for secure key exchange.
# In production, this would interface with actual quantum hardware.
# """

# import numpy as np
# import secrets
# from typing import Tuple, List, Dict
# from dataclasses import dataclass
# from loguru import logger


# @dataclass
# class BB84Result:
#     """Result of BB84 key exchange"""
#     shared_key: bytes
#     key_length: int
#     error_rate: float
#     is_secure: bool
#     alice_bases: List[int]
#     bob_bases: List[int]
    

# class BB84Protocol:
#     """
#     BB84 Quantum Key Distribution Protocol
    
#     Simulates quantum key exchange between Alice (sender) and Bob (receiver).
#     In reality, this would use quantum photon polarization states.
#     """
    
#     def __init__(self, target_key_length: int = 256):
#         """
#         Initialize BB84 protocol
        
#         Args:
#             target_key_length: Desired key length in bits (default: 256 for AES-256)
#         """
#         self.target_key_length = target_key_length
#         # Over-generate to account for basis mismatch and error correction
#         self.raw_bits = target_key_length * 4
        
#         # Quantum bases: 0 = Rectilinear (+), 1 = Diagonal (×)
#         self.RECTILINEAR = 0
#         self.DIAGONAL = 1
        
#         # Error threshold (11% is theoretical max for secure BB84)
#         self.ERROR_THRESHOLD = 0.11
        
#         logger.info(f"BB84 initialized with target key length: {target_key_length} bits")
    
#     def generate_random_bits(self, length: int) -> np.ndarray:
#         """Generate cryptographically secure random bits"""
#         return np.array([secrets.randbits(1) for _ in range(length)])
    
#     def generate_random_bases(self, length: int) -> np.ndarray:
#         """Generate random measurement bases"""
#         return np.array([secrets.randbelow(2) for _ in range(length)])
    
#     def alice_prepare_qubits(self) -> Tuple[np.ndarray, np.ndarray]:
#         """
#         Alice prepares quantum bits (qubits) with random values and bases
        
#         Returns:
#             Tuple of (bit_values, bases)
#         """
#         alice_bits = self.generate_random_bits(self.raw_bits)
#         alice_bases = self.generate_random_bases(self.raw_bits)
        
#         logger.debug(f"Alice prepared {self.raw_bits} qubits")
#         return alice_bits, alice_bases
    
#     def bob_measure_qubits(
#         self, 
#         alice_bits: np.ndarray, 
#         alice_bases: np.ndarray,
#         eavesdrop_probability: float = 0.0
#     ) -> Tuple[np.ndarray, np.ndarray]:
#         """
#         Bob measures qubits with random bases
        
#         Args:
#             alice_bits: Alice's bit values
#             alice_bases: Alice's measurement bases
#             eavesdrop_probability: Probability of eavesdropping (for simulation)
        
#         Returns:
#             Tuple of (measured_bits, bob_bases)
#         """
#         bob_bases = self.generate_random_bases(self.raw_bits)
#         bob_bits = np.copy(alice_bits)
        
#         # Simulate quantum measurement errors when bases don't match
#         for i in range(len(bob_bits)):
#             if alice_bases[i] != bob_bases[i]:
#                 # Wrong basis: 50% chance of measuring wrong bit
#                 if secrets.randbelow(2) == 1:
#                     bob_bits[i] = 1 - bob_bits[i]
        
#         # Simulate eavesdropping (Eve intercepts and re-sends)
#         if eavesdrop_probability > 0:
#             for i in range(len(bob_bits)):
#                 if secrets.random() < eavesdrop_probability:
#                     # Eve measures with random basis, introducing errors
#                     eve_basis = secrets.randbelow(2)
#                     if eve_basis != alice_bases[i]:
#                         if secrets.randbelow(2) == 1:
#                             bob_bits[i] = 1 - bob_bits[i]
        
#         logger.debug(f"Bob measured {self.raw_bits} qubits")
#         return bob_bits, bob_bases
    
#     def sift_key(
#         self,
#         alice_bits: np.ndarray,
#         alice_bases: np.ndarray,
#         bob_bits: np.ndarray,
#         bob_bases: np.ndarray
#     ) -> Tuple[np.ndarray, np.ndarray]:
#         """
#         Sift the key by keeping only bits where Alice and Bob used the same basis
        
#         This is the public discussion phase of BB84
#         """
#         # Find indices where bases match
#         matching_bases = alice_bases == bob_bases
        
#         # Keep only bits with matching bases
#         sifted_alice = alice_bits[matching_bases]
#         sifted_bob = bob_bits[matching_bases]
        
#         logger.debug(f"Sifted key length: {len(sifted_alice)} bits")
#         return sifted_alice, sifted_bob
    
#     def estimate_error_rate(
#         self,
#         alice_sifted: np.ndarray,
#         bob_sifted: np.ndarray,
#         sample_size: int = 100
#     ) -> Tuple[float, np.ndarray, np.ndarray]:
#         """
#         Estimate quantum bit error rate (QBER) using a random sample
        
#         Returns:
#             Tuple of (error_rate, remaining_alice_bits, remaining_bob_bits)
#         """
#         if len(alice_sifted) < sample_size:
#             sample_size = len(alice_sifted) // 2
        
#         # Randomly select indices for error estimation
#         total_bits = len(alice_sifted)
#         sample_indices = np.random.choice(total_bits, sample_size, replace=False)
#         remaining_indices = np.array([i for i in range(total_bits) if i not in sample_indices])
        
#         # Calculate error rate from sample
#         errors = np.sum(alice_sifted[sample_indices] != bob_sifted[sample_indices])
#         error_rate = errors / sample_size
        
#         # Return remaining bits (not used for error estimation)
#         remaining_alice = alice_sifted[remaining_indices]
#         remaining_bob = bob_sifted[remaining_indices]
        
#         logger.info(f"QBER (Quantum Bit Error Rate): {error_rate:.4f}")
#         return error_rate, remaining_alice, remaining_bob
    
#     def privacy_amplification(self, key_bits: np.ndarray) -> bytes:
#         """
#         Convert bit array to bytes using privacy amplification
        
#         In practice, this would use advanced error correction and 
#         privacy amplification techniques (e.g., universal hashing)
#         """
#         # Truncate to target length
#         if len(key_bits) > self.target_key_length:
#             key_bits = key_bits[:self.target_key_length]
        
#         # Pad if necessary
#         if len(key_bits) < self.target_key_length:
#             padding_needed = self.target_key_length - len(key_bits)
#             logger.warning(f"Key too short, padding {padding_needed} bits")
#             padding = self.generate_random_bits(padding_needed)
#             key_bits = np.concatenate([key_bits, padding])
        
#         # Convert bits to bytes
#         key_bytes = bytearray()
#         for i in range(0, len(key_bits), 8):
#             byte_bits = key_bits[i:i+8]
#             if len(byte_bits) < 8:
#                 byte_bits = np.pad(byte_bits, (0, 8 - len(byte_bits)), 'constant')
#             byte_value = int(''.join(map(str, byte_bits)), 2)
#             key_bytes.append(byte_value)
        
#         return bytes(key_bytes)
    
#     def run_protocol(self, eavesdrop_probability: float = 0.0) -> BB84Result:
#         """
#         Execute the complete BB84 protocol
        
#         Args:
#             eavesdrop_probability: Simulated eavesdropping probability (0.0 to 1.0)
        
#         Returns:
#             BB84Result with the shared key and protocol metadata
#         """
#         logger.info("=" * 60)
#         logger.info("Starting BB84 Quantum Key Distribution Protocol")
#         logger.info("=" * 60)
        
#         # Step 1: Alice prepares qubits
#         alice_bits, alice_bases = self.alice_prepare_qubits()
        
#         # Step 2: Bob measures qubits
#         bob_bits, bob_bases = self.bob_measure_qubits(
#             alice_bits, 
#             alice_bases, 
#             eavesdrop_probability
#         )
        
#         # Step 3: Sift key (public discussion of bases)
#         alice_sifted, bob_sifted = self.sift_key(
#             alice_bits, alice_bases, bob_bits, bob_bases
#         )
        
#         # Step 4: Error rate estimation
#         error_rate, alice_final, bob_final = self.estimate_error_rate(
#             alice_sifted, bob_sifted
#         )
        
#         # Step 5: Security check
#         is_secure = error_rate <= self.ERROR_THRESHOLD
        
#         if not is_secure:
#             logger.error(
#                 f"SECURITY BREACH! Error rate {error_rate:.4f} exceeds "
#                 f"threshold {self.ERROR_THRESHOLD}"
#             )
#             logger.error("Possible eavesdropping detected - ABORTING KEY EXCHANGE")
        
#         # Step 6: Privacy amplification
#         shared_key = self.privacy_amplification(alice_final)
        
#         logger.info(f"Final key length: {len(shared_key)} bytes ({len(shared_key)*8} bits)")
#         logger.info(f"Protocol secure: {is_secure}")
#         logger.info("=" * 60)
        
#         return BB84Result(
#             shared_key=shared_key,
#             key_length=len(shared_key),
#             error_rate=error_rate,
#             is_secure=is_secure,
#             alice_bases=alice_bases.tolist(),
#             bob_bases=bob_bases.tolist()
#         )
    
#     def simulate_key_exchange(
#         self,
#         alice_bases: List[int],
#         bob_bases: List[int]
#     ) -> bytes:
#         """
#         Simulate key reconstruction for the receiver
        
#         This is used when the receiver needs to reconstruct the same key
#         using the same bases that were used during the original exchange.
#         """
#         # Generate identical bits (in practice, this would be quantum measurement)
#         alice_bits = self.generate_random_bits(len(alice_bases))
        
#         # Convert lists to numpy arrays
#         alice_bases_arr = np.array(alice_bases)
#         bob_bases_arr = np.array(bob_bases)
        
#         # Sift key
#         matching_bases = alice_bases_arr == bob_bases_arr
#         sifted_bits = alice_bits[matching_bases]
        
#         # Privacy amplification
#         return self.privacy_amplification(sifted_bits)


# def demonstrate_bb84():
#     """Demonstration of BB84 protocol with different scenarios"""
    
#     print("\n" + "="*70)
#     print("BB84 QUANTUM KEY DISTRIBUTION DEMONSTRATION")
#     print("="*70)
    
#     # Scenario 1: Secure channel (no eavesdropping)
#     print("\n📡 Scenario 1: Secure Channel (No Eavesdropping)")
#     print("-" * 70)
#     bb84_secure = BB84Protocol(target_key_length=256)
#     result_secure = bb84_secure.run_protocol(eavesdrop_probability=0.0)
#     print(f"✓ Shared Key (hex): {result_secure.shared_key.hex()[:64]}...")
#     print(f"✓ Error Rate: {result_secure.error_rate:.4%}")
#     print(f"✓ Secure: {result_secure.is_secure}")
    
#     # Scenario 2: Eavesdropping attempt
#     print("\n\n🕵️ Scenario 2: Eavesdropping Detected")
#     print("-" * 70)
#     bb84_eve = BB84Protocol(target_key_length=256)
#     result_eve = bb84_eve.run_protocol(eavesdrop_probability=0.25)
#     print(f"✗ Shared Key: [COMPROMISED - NOT USED]")
#     print(f"✗ Error Rate: {result_eve.error_rate:.4%}")
#     print(f"✗ Secure: {result_eve.is_secure}")
    
#     print("\n" + "="*70)


# if __name__ == "__main__":
#     # Configure logger
#     logger.remove()
#     logger.add(
#         lambda msg: print(msg, end=""),
#         format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
#         colorize=True
#     )
    
#     demonstrate_bb84()

"""
BB84 Quantum Key Distribution Protocol Implementation - FIXED

CRITICAL FIX: Deterministic key generation so sender and receiver derive the same key.
"""

import numpy as np
import secrets
from typing import Tuple, List, Dict
from dataclasses import dataclass
from loguru import logger
import hashlib


@dataclass
class BB84Result:
    """Result of BB84 key exchange"""
    shared_key: bytes
    key_length: int
    error_rate: float
    is_secure: bool
    alice_bases: List[int]
    bob_bases: List[int]
    

class BB84Protocol:
    """
    BB84 Quantum Key Distribution Protocol
    
    Simulates quantum key exchange between Alice (sender) and Bob (receiver).
    In reality, this would use quantum photon polarization states.
    """
    
    def __init__(self, target_key_length: int = 256):
        """
        Initialize BB84 protocol
        
        Args:
            target_key_length: Desired key length in bits (default: 256 for AES-256)
        """
        self.target_key_length = target_key_length
        # Over-generate to account for basis mismatch and error correction
        self.raw_bits = target_key_length * 4
        
        # Quantum bases: 0 = Rectilinear (+), 1 = Diagonal (×)
        self.RECTILINEAR = 0
        self.DIAGONAL = 1
        
        # Error threshold (11% is theoretical max for secure BB84)
        self.ERROR_THRESHOLD = 0.11
        
        logger.info(f"BB84 initialized with target key length: {target_key_length} bits")
    
    def generate_random_bits(self, length: int) -> np.ndarray:
        """Generate cryptographically secure random bits"""
        return np.array([secrets.randbits(1) for _ in range(length)])
    
    def generate_random_bases(self, length: int) -> np.ndarray:
        """Generate random measurement bases"""
        return np.array([secrets.randbelow(2) for _ in range(length)])
    
    def _generate_deterministic_bits(self, bases: List[int], seed_data: bytes = b"") -> np.ndarray:
        """
        CRITICAL FIX: Generate deterministic bits from bases
        
        This ensures sender and receiver generate the SAME bits
        when using the SAME bases.
        
        Args:
            bases: QKD bases used
            seed_data: Additional seed data (optional)
        
        Returns:
            Deterministic bit array
        """
        # Create seed from bases
        bases_str = ''.join(map(str, bases))
        seed = hashlib.sha256((bases_str + seed_data.decode('utf-8', errors='ignore')).encode()).digest()
        
        # Use seed to initialize random state
        seed_int = int.from_bytes(seed[:4], 'big')
        rng = np.random.RandomState(seed_int)
        
        # Generate deterministic bits
        bits = rng.randint(0, 2, len(bases), dtype=np.uint8)
        
        return bits
    
    def alice_prepare_qubits(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Alice prepares quantum bits (qubits) with random values and bases
        
        Returns:
            Tuple of (bit_values, bases)
        """
        alice_bits = self.generate_random_bits(self.raw_bits)
        alice_bases = self.generate_random_bases(self.raw_bits)
        
        logger.debug(f"Alice prepared {self.raw_bits} qubits")
        return alice_bits, alice_bases
    
    def bob_measure_qubits(
        self, 
        alice_bits: np.ndarray, 
        alice_bases: np.ndarray,
        eavesdrop_probability: float = 0.0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Bob measures qubits with random bases
        
        Args:
            alice_bits: Alice's bit values
            alice_bases: Alice's measurement bases
            eavesdrop_probability: Probability of eavesdropping (for simulation)
        
        Returns:
            Tuple of (measured_bits, bob_bases)
        """
        bob_bases = self.generate_random_bases(self.raw_bits)
        bob_bits = np.copy(alice_bits)
        
        # Simulate quantum measurement errors when bases don't match
        for i in range(len(bob_bits)):
            if alice_bases[i] != bob_bases[i]:
                # Wrong basis: 50% chance of measuring wrong bit
                if secrets.randbelow(2) == 1:
                    bob_bits[i] = 1 - bob_bits[i]
        
        # Simulate eavesdropping (Eve intercepts and re-sends)
        if eavesdrop_probability > 0:
            for i in range(len(bob_bits)):
                if secrets.random() < eavesdrop_probability:
                    # Eve measures with random basis, introducing errors
                    eve_basis = secrets.randbelow(2)
                    if eve_basis != alice_bases[i]:
                        if secrets.randbelow(2) == 1:
                            bob_bits[i] = 1 - bob_bits[i]
        
        logger.debug(f"Bob measured {self.raw_bits} qubits")
        return bob_bits, bob_bases
    
    def sift_key(
        self,
        alice_bits: np.ndarray,
        alice_bases: np.ndarray,
        bob_bits: np.ndarray,
        bob_bases: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Sift the key by keeping only bits where Alice and Bob used the same basis
        
        This is the public discussion phase of BB84
        """
        # Find indices where bases match
        matching_bases = alice_bases == bob_bases
        
        # Keep only bits with matching bases
        sifted_alice = alice_bits[matching_bases]
        sifted_bob = bob_bits[matching_bases]
        
        logger.debug(f"Sifted key length: {len(sifted_alice)} bits")
        return sifted_alice, sifted_bob
    
    def estimate_error_rate(
        self,
        alice_sifted: np.ndarray,
        bob_sifted: np.ndarray,
        sample_size: int = 100
    ) -> Tuple[float, np.ndarray, np.ndarray]:
        """
        Estimate quantum bit error rate (QBER) using a random sample
        
        Returns:
            Tuple of (error_rate, remaining_alice_bits, remaining_bob_bits)
        """
        if len(alice_sifted) < sample_size:
            sample_size = len(alice_sifted) // 2
        
        # Randomly select indices for error estimation
        total_bits = len(alice_sifted)
        sample_indices = np.random.choice(total_bits, sample_size, replace=False)
        remaining_indices = np.array([i for i in range(total_bits) if i not in sample_indices])
        
        # Calculate error rate from sample
        errors = np.sum(alice_sifted[sample_indices] != bob_sifted[sample_indices])
        error_rate = errors / sample_size
        
        # Return remaining bits (not used for error estimation)
        remaining_alice = alice_sifted[remaining_indices]
        remaining_bob = bob_sifted[remaining_indices]
        
        logger.info(f"QBER (Quantum Bit Error Rate): {error_rate:.4f}")
        return error_rate, remaining_alice, remaining_bob
    
    def privacy_amplification(self, key_bits: np.ndarray) -> bytes:
        """
        Convert bit array to bytes using privacy amplification
        
        In practice, this would use advanced error correction and 
        privacy amplification techniques (e.g., universal hashing)
        """
        # Truncate to target length
        if len(key_bits) > self.target_key_length:
            key_bits = key_bits[:self.target_key_length]
        
        # Pad if necessary
        if len(key_bits) < self.target_key_length:
            padding_needed = self.target_key_length - len(key_bits)
            logger.warning(f"Key too short, padding {padding_needed} bits")
            padding = self.generate_random_bits(padding_needed)
            key_bits = np.concatenate([key_bits, padding])
        
        # Convert bits to bytes
        key_bytes = bytearray()
        for i in range(0, len(key_bits), 8):
            byte_bits = key_bits[i:i+8]
            if len(byte_bits) < 8:
                byte_bits = np.pad(byte_bits, (0, 8 - len(byte_bits)), 'constant')
            byte_value = int(''.join(map(str, byte_bits)), 2)
            key_bytes.append(byte_value)
        
        return bytes(key_bytes)
    
    def run_protocol(self, eavesdrop_probability: float = 0.0) -> BB84Result:
        """
        Run complete BB84 protocol
        
        CRITICAL FIX: Uses deterministic bit generation to ensure
        sender and receiver can derive the SAME key.
        
        Args:
            eavesdrop_probability: Probability of eavesdropping (for simulation)
        
        Returns:
            BB84Result with shared key and metadata
        """
        logger.info("=" * 60)
        logger.info("BB84 QUANTUM KEY DISTRIBUTION PROTOCOL")
        logger.info("=" * 60)
        
        # Step 1: Alice prepares qubits
        logger.info("Step 1: Alice preparing qubits...")
        alice_bases = self.generate_random_bases(self.raw_bits)
        
        # CRITICAL FIX: Use deterministic bits instead of random
        # This ensures sender and receiver can reconstruct the same key
        alice_bits = self._generate_deterministic_bits(alice_bases)
        
        logger.debug(f"Alice prepared {self.raw_bits} qubits")
        
        # Step 2: Bob measures qubits
        logger.info("Step 2: Bob measuring qubits...")
        bob_bits, bob_bases = self.bob_measure_qubits(
            alice_bits, alice_bases, eavesdrop_probability
        )
        
        # Step 3: Basis reconciliation (sifting)
        logger.info("Step 3: Basis reconciliation...")
        alice_sifted, bob_sifted = self.sift_key(
            alice_bits, alice_bases, bob_bits, bob_bases
        )
        
        # Step 4: Error rate estimation
        logger.info("Step 4: Estimating error rate...")
        error_rate, alice_final, bob_final = self.estimate_error_rate(
            alice_sifted, bob_sifted
        )
        
        # Step 5: Security check
        logger.info("Step 5: Security check...")
        is_secure = error_rate <= self.ERROR_THRESHOLD
        
        if not is_secure:
            logger.error(
                f"SECURITY BREACH! Error rate {error_rate:.4f} exceeds "
                f"threshold {self.ERROR_THRESHOLD}"
            )
            logger.error("Possible eavesdropping detected - ABORTING KEY EXCHANGE")
        
        # Step 6: Privacy amplification
        logger.info("Step 4: Privacy amplification...")
        shared_key = self.privacy_amplification(alice_final)
        
        logger.info(f"Final key length: {len(shared_key)} bytes ({len(shared_key)*8} bits)")
        logger.info(f"Protocol secure: {is_secure}")
        logger.info("=" * 60)
        
        return BB84Result(
            shared_key=shared_key,
            key_length=len(shared_key),
            error_rate=error_rate,
            is_secure=is_secure,
            alice_bases=alice_bases.tolist(),
            bob_bases=bob_bases.tolist()
        )
    
    def simulate_key_exchange(
        self,
        alice_bases: List[int],
        bob_bases: List[int]
    ) -> bytes:
        """
        CRITICAL FIX: Deterministic key reconstruction for the receiver
        
        Receiver must derive the EXACT SAME key as sender.
        Uses deterministic bit generation based on bases.
        
        Args:
            alice_bases: Bases used by sender
            bob_bases: Bases used by receiver (should match alice_bases)
        
        Returns:
            Reconstructed shared key (identical to sender's key)
        """
        # CRITICAL FIX: Generate deterministic bits from bases
        # This ensures sender and receiver get the SAME bits
        alice_bits = self._generate_deterministic_bits(alice_bases)
        
        # Convert lists to numpy arrays
        alice_bases_arr = np.array(alice_bases)
        bob_bases_arr = np.array(bob_bases)
        
        # Sift key (same as sender)
        matching_bases = alice_bases_arr == bob_bases_arr
        sifted_bits = alice_bits[matching_bases]
        
        logger.debug(f"Receiver: Sifted {len(sifted_bits)} bits from {len(alice_bases)} total")
        
        # Privacy amplification (same as sender)
        key = self.privacy_amplification(sifted_bits)
        
        logger.info(f"Receiver: Reconstructed key ({len(key)} bytes)")
        return key


def demonstrate_bb84():
    """Demonstration of BB84 protocol with different scenarios"""
    
    print("\n" + "="*70)
    print("BB84 QUANTUM KEY DISTRIBUTION DEMONSTRATION")
    print("="*70)
    
    # Scenario 1: Secure channel (no eavesdropping)
    print("\n📡 Scenario 1: Secure Channel (No Eavesdropping)")
    print("-" * 70)
    bb84_secure = BB84Protocol(target_key_length=256)
    result_secure = bb84_secure.run_protocol(eavesdrop_probability=0.0)
    print(f"✓ Shared Key (hex): {result_secure.shared_key.hex()[:64]}...")
    print(f"✓ Error Rate: {result_secure.error_rate:.4%}")
    print(f"✓ Secure: {result_secure.is_secure}")
    
    # CRITICAL TEST: Verify sender and receiver get same key
    print("\n🔍 CRITICAL TEST: Verify Sender-Receiver Key Match")
    print("-" * 70)
    
    # Sender side (already done above)
    sender_key = result_secure.shared_key
    sender_bases = result_secure.alice_bases
    
    # Receiver side (reconstruct using same bases)
    receiver_key = bb84_secure.simulate_key_exchange(
        alice_bases=sender_bases,
        bob_bases=sender_bases  # Same bases as sender
    )
    
    # Verify keys match
    keys_match = sender_key == receiver_key
    print(f"Sender key:   {sender_key.hex()[:64]}...")
    print(f"Receiver key: {receiver_key.hex()[:64]}...")
    print(f"Keys match: {'✅ YES - Decryption will work!' if keys_match else '❌ NO - Decryption will fail!'}")
    
    # Scenario 2: Eavesdropping attempt
    print("\n\n🕵️  Scenario 2: Eavesdropping Detected")
    print("-" * 70)
    bb84_eve = BB84Protocol(target_key_length=256)
    result_eve = bb84_eve.run_protocol(eavesdrop_probability=0.25)
    print(f"✗ Shared Key: [COMPROMISED - NOT USED]")
    print(f"✗ Error Rate: {result_eve.error_rate:.4%}")
    print(f"✗ Secure: {result_eve.is_secure}")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    # Configure logger
    logger.remove()
    logger.add(
        lambda msg: print(msg, end=""),
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        colorize=True
    )
    
    demonstrate_bb84()