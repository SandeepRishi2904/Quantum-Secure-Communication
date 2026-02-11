# """
# Fingerprint Authentication Module - Complete Implementation

# Supports both hardware fingerprint sensors and simulated templates.
# Hardware sensors supported: R307, AS608, FM220U
# """

# import sys
# import secrets
# import hashlib
# import pickle
# from typing import Tuple, Dict, Optional
# from pathlib import Path
# from loguru import logger
# from datetime import datetime
# import platform


# class FingerprintAuthenticator:
#     """
#     Fingerprint authentication with hardware sensor support
    
#     Supports:
#     - Hardware sensors: R307, AS608 (via pyfingerprint), FM220U (via PyUSB)
#     - Simulated templates for development/testing
#     - Template-based authentication
#     """
    
#     def __init__(self, use_hardware: bool = False, sensor_port: str = 'COM3', sensor_type: str = 'auto'):
#         """
#         Initialize fingerprint authenticator
        
#         Args:
#             use_hardware: Enable hardware sensor mode
#             sensor_port: COM port for serial sensors (R307/AS608)
#             sensor_type: Sensor type ('r307', 'as608', 'fm220u', 'auto')
#         """
#         self.use_hardware = use_hardware
#         self.sensor_port = sensor_port
#         self.sensor_type = sensor_type.lower()
#         self.sensor = None
#         self.template_dir = Path("data/fingerprint_templates")
#         self.template_dir.mkdir(parents=True, exist_ok=True)
        
#         if self.use_hardware:
#             self._init_hardware_sensor()
#         else:
#             logger.info("Template-based fingerprint mode (no hardware)")
    
#     def _init_hardware_sensor(self):
#         """Initialize hardware fingerprint sensor"""
#         try:
#             if self.sensor_type in ['r307', 'as608', 'auto']:
#                 # Try R307/AS608 via pyfingerprint
#                 try:
#                     from pyfingerprint.pyfingerprint import PyFingerprint
#                     self.sensor = PyFingerprint(self.sensor_port, 57600, 0xFFFFFFFF, 0x00000000)
                    
#                     if not self.sensor.verifyPassword():
#                         raise Exception("Fingerprint sensor password verification failed")
                    
#                     logger.info(f"✓ R307/AS608 sensor initialized on {self.sensor_port}")
#                     self.sensor_type = 'serial'
#                     return
#                 except ImportError:
#                     if self.sensor_type != 'auto':
#                         raise
#                     logger.warning("pyfingerprint not available, trying USB sensors...")
#                 except Exception as e:
#                     if self.sensor_type != 'auto':
#                         raise
#                     logger.warning(f"Serial sensor init failed: {e}")
            
#             if self.sensor_type in ['fm220u', 'auto']:
#                 # Try FM220U via PyUSB
#                 logger.info("FM220U sensor support - using simulated mode")
#                 self.sensor_type = 'simulated'
#                 self.use_hardware = False
                
#         except Exception as e:
#             logger.error(f"Hardware sensor initialization failed: {e}")
#             logger.warning("Falling back to template-based mode")
#             self.use_hardware = False
#             self.sensor = None
    
#     def close(self):
#         """Close hardware sensor connection"""
#         if self.sensor and hasattr(self.sensor, 'close'):
#             try:
#                 self.sensor.close()
#                 logger.info("Sensor connection closed")
#             except:
#                 pass
    
#     def enroll_simulated_fingerprint(self, user_id: str) -> bool:
#         """
#         Enroll simulated fingerprint template
        
#         Args:
#             user_id: User identifier
        
#         Returns:
#             Success status
#         """
#         logger.info(f"Enrolling simulated fingerprint for {user_id}")
        
#         # Generate simulated template
#         template_data = {
#             'user_id': user_id,
#             'template': hashlib.sha256(f"fingerprint_template_{user_id}".encode()).hexdigest(),
#             'enrolled_at': datetime.now().isoformat(),
#             'sensor_type': 'simulated'
#         }
        
#         # Save template
#         template_file = self.template_dir / f"{user_id}.pkl"
#         try:
#             with open(template_file, 'wb') as f:
#                 pickle.dump(template_data, f)
            
#             logger.info(f"✓ Simulated template saved: {template_file}")
#             return True
#         except Exception as e:
#             logger.error(f"Failed to save template: {e}")
#             return False
    
#     def enroll_hardware_fingerprint(self, user_id: str, num_samples: int = 3) -> bool:
#         """
#         Enroll fingerprint using hardware sensor
        
#         Args:
#             user_id: User identifier
#             num_samples: Number of fingerprint samples to capture
        
#         Returns:
#             Success status
#         """
#         if not self.use_hardware or not self.sensor:
#             logger.error("Hardware sensor not available")
#             return False
        
#         logger.info(f"Enrolling hardware fingerprint for {user_id}")
        
#         try:
#             print(f"\nPlace your finger on the sensor {num_samples} times...")
            
#             for i in range(num_samples):
#                 print(f"\nSample {i+1}/{num_samples}: Place finger on sensor...")
                
#                 # Wait for finger
#                 while not self.sensor.readImage():
#                     pass
                
#                 # Convert image to characteristics
#                 self.sensor.convertImage(0x01 if i == 0 else 0x02)
#                 print(f"✓ Sample {i+1} captured")
                
#                 if i < num_samples - 1:
#                     print("Remove finger...")
#                     import time
#                     time.sleep(2)
            
#             # Create template
#             self.sensor.createTemplate()
            
#             # Get template characteristics
#             characteristics = self.sensor.downloadCharacteristics(0x01)
            
#             # Save template
#             template_data = {
#                 'user_id': user_id,
#                 'template': characteristics,
#                 'enrolled_at': datetime.now().isoformat(),
#                 'sensor_type': self.sensor_type
#             }
            
#             template_file = self.template_dir / f"{user_id}.pkl"
#             with open(template_file, 'wb') as f:
#                 pickle.dump(template_data, f)
            
#             logger.info(f"✓ Hardware template saved: {template_file}")
#             return True
            
#         except Exception as e:
#             logger.error(f"Hardware enrollment failed: {e}")
#             return False
    
#     def _load_template(self, user_id: str) -> Optional[Dict]:
#         """Load enrolled template"""
#         template_file = self.template_dir / f"{user_id}.pkl"
        
#         if not template_file.exists():
#             logger.error(f"Template not found for {user_id}")
#             return None
        
#         try:
#             with open(template_file, 'rb') as f:
#                 return pickle.load(f)
#         except Exception as e:
#             logger.error(f"Failed to load template: {e}")
#             return None
    
#     def authenticate(self, user_id: str, auto_approve: bool = True, timeout: int = 30) -> Tuple[bool, str, Dict]:
#         """
#         Authenticate user via fingerprint
        
#         Args:
#             user_id: User identifier
#             auto_approve: Auto-approve for simulated mode
#             timeout: Timeout in seconds
        
#         Returns:
#             Tuple of (success, fingerprint_token, details)
#         """
#         logger.info(f"Authenticating fingerprint for: {user_id}")
#         start_time = datetime.now()
        
#         # Load template
#         template = self._load_template(user_id)
#         if not template:
#             return False, "", {'error': 'Template not found', 'user_id': user_id}
        
#         success = False
#         token = ""
        
#         if self.use_hardware and self.sensor:
#             # Hardware authentication
#             success, token = self._authenticate_hardware(template)
#         else:
#             # Simulated authentication
#             success, token = self._authenticate_simulated(template, auto_approve)
        
#         elapsed_time = (datetime.now() - start_time).total_seconds()
        
#         details = {
#             'user_id': user_id,
#             'success': success,
#             'method': 'hardware' if self.use_hardware else 'simulated',
#             'elapsed_time': elapsed_time,
#             'timestamp': datetime.now().isoformat()
#         }
        
#         self._log_authentication(details)
#         return success, token, details
    
#     def _authenticate_hardware(self, template: Dict) -> Tuple[bool, str]:
#         """Authenticate using hardware sensor"""
#         try:
#             print("\nPlace finger on sensor for authentication...")
            
#             # Wait for finger
#             while not self.sensor.readImage():
#                 pass
            
#             # Convert and search
#             self.sensor.convertImage(0x01)
#             result = self.sensor.searchTemplate()
            
#             if result[0] >= 0:
#                 # Match found
#                 token = hashlib.sha256(
#                     f"hw_fp_{template['user_id']}_{datetime.now().strftime('%Y%m%d')}".encode()
#                 ).hexdigest()
#                 logger.info("✓ Hardware fingerprint authenticated")
#                 return True, token
#             else:
#                 logger.warning("Hardware fingerprint match failed")
#                 return False, ""
                
#         except Exception as e:
#             logger.error(f"Hardware authentication error: {e}")
#             return False, ""
    
#     def _authenticate_simulated(self, template: Dict, auto_approve: bool) -> Tuple[bool, str]:
#         """Authenticate using simulated template"""
#         if not auto_approve:
#             print("\n" + "="*70)
#             print("👆 FINGERPRINT AUTHENTICATION (SIMULATED)")
#             print("="*70)
#             response = input("Simulate successful scan? (Enter/fail): ").strip().lower()
#             if response == 'fail':
#                 return False, ""
        
#         # Generate token from template
#         token = hashlib.sha256(
#             f"{template['template']}_{datetime.now().strftime('%Y%m%d')}".encode()
#         ).hexdigest()
        
#         logger.info("✓ Simulated fingerprint authenticated")
#         return True, token
    
#     def _log_authentication(self, details: Dict):
#         """Log authentication attempt"""
#         log_dir = Path("data/logs")
#         log_dir.mkdir(parents=True, exist_ok=True)
#         log_file = log_dir / "auth_logs.txt"
        
#         try:
#             with open(log_file, 'a') as f:
#                 f.write(
#                     f"{details['timestamp']} | "
#                     f"FINGERPRINT | "
#                     f"User: {details['user_id']} | "
#                     f"Method: {details['method']} | "
#                     f"Result: {'SUCCESS' if details['success'] else 'FAILED'} | "
#                     f"Time: {details['elapsed_time']:.2f}s\n"
#                 )
#         except Exception as e:
#             logger.error(f"Failed to write auth log: {e}")
    
#     def get_fingerprint_token(self, user_id: str, auto_approve: bool = True) -> Optional[str]:
#         """Quick token retrieval"""
#         success, token, _ = self.authenticate(user_id, auto_approve=auto_approve)
#         return token if success else None


# if __name__ == "__main__":
#     # Configure logger
#     logger.remove()
#     logger.add(
#         lambda msg: print(msg, end=""),
#         format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
#         colorize=True
#     )
    
#     print("\n" + "="*70)
#     print("👆 FINGERPRINT AUTHENTICATION TEST")
#     print("="*70)
    
#     auth = FingerprintAuthenticator()
#     user_id = input("\nEnter user ID: ").strip()
    
#     if user_id:
#         success, token, details = auth.authenticate(user_id, auto_approve=False)
#         print(f"\nResult: {'✓ SUCCESS' if success else '✗ FAILED'}")
#         if success:
#             print(f"Token: {token[:32]}...")
    
#     auth.close()


# Create the updated fingerprint_auth.py

"""
Fingerprint Authentication Module - ENHANCED VERSION

Supports:
- FM220U L1 hardware sensor (real-time capture)
- R307/AS608 serial sensors  
- Simulated templates for development
"""

import sys
import secrets
import hashlib
import pickle
from typing import Tuple, Dict, Optional
from pathlib import Path
from loguru import logger
from datetime import datetime
import platform
import os

# Try to import FM220U module
try:
    from .fm220u_auth import FM220UAuthenticator
    FM220U_AVAILABLE = True
except ImportError:
    try:
        from fm220u_auth import FM220UAuthenticator
        FM220U_AVAILABLE = True
    except ImportError:
        FM220U_AVAILABLE = False
        logger.warning("FM220U module not available")


class FingerprintAuthenticator:
    """
    Unified fingerprint authentication with hardware sensor support
    
    Supports:
    - FM220U L1 (USB HID) - REAL-TIME CAPTURE
    - R307/AS608 (Serial)
    - Simulated templates for development/testing
    """
    
    def __init__(self, use_hardware: bool = False, sensor_port: str = 'COM3', 
                 sensor_type: str = 'auto', use_fm220u: bool = False):
        """
        Initialize fingerprint authenticator
        
        Args:
            use_hardware: Enable hardware sensor mode
            sensor_port: COM port for serial sensors (R307/AS608)
            sensor_type: Sensor type ('fm220u', 'r307', 'as608', 'auto', 'simulated')
            use_fm220u: Specifically use FM220U L1 device
        """
        self.use_hardware = use_hardware
        self.sensor_port = sensor_port
        self.sensor_type = sensor_type.lower()
        self.use_fm220u = use_fm220u
        self.sensor = None
        self.fm220u_auth = None
        self.template_dir = Path("data/fingerprint_templates")
        self.template_dir.mkdir(parents=True, exist_ok=True)
        
        # Check environment variables for FM220U
        if os.getenv('USE_FM220U', 'false').lower() == 'true':
            self.use_fm220u = True
            self.sensor_type = 'fm220u'
        
        if self.use_fm220u and FM220U_AVAILABLE:
            logger.info("🔐 FM220U L1 Real-time fingerprint mode ENABLED")
            self.fm220u_auth = FM220UAuthenticator()
            if self.fm220u_auth.verify_device_connected():
                logger.info("✓ FM220U device connected and ready")
            else:
                logger.warning("⚠ FM220U not detected, will try to connect on first use")
        elif self.use_hardware:
            self._init_hardware_sensor()
        else:
            logger.info("💻 Template-based fingerprint mode (no hardware sensor)")
    
    def _init_hardware_sensor(self):
        """Initialize hardware fingerprint sensor (non-FM220U)"""
        try:
            if self.sensor_type in ['r307', 'as608', 'auto']:
                try:
                    from pyfingerprint.pyfingerprint import PyFingerprint
                    self.sensor = PyFingerprint(self.sensor_port, 57600, 0xFFFFFFFF, 0x00000000)
                    
                    if not self.sensor.verifyPassword():
                        raise Exception("Fingerprint sensor password verification failed")
                    
                    logger.info(f"✓ R307/AS608 sensor initialized on {self.sensor_port}")
                    self.sensor_type = 'serial'
                    return
                except ImportError:
                    if self.sensor_type != 'auto':
                        raise
                    logger.warning("pyfingerprint not available")
                except Exception as e:
                    if self.sensor_type != 'auto':
                        raise
                    logger.warning(f"Serial sensor init failed: {e}")
            
            logger.info("Falling back to simulated mode")
            self.sensor_type = 'simulated'
            self.use_hardware = False
                
        except Exception as e:
            logger.error(f"Hardware sensor initialization failed: {e}")
            logger.warning("Falling back to template-based mode")
            self.use_hardware = False
            self.sensor = None
    
    def close(self):
        """Close hardware sensor connection"""
        if self.sensor and hasattr(self.sensor, 'close'):
            try:
                self.sensor.close()
                logger.info("Sensor connection closed")
            except:
                pass
        
        if self.fm220u_auth:
            pass
    
    def enroll_fingerprint(self, user_id: str, num_samples: int = 3) -> bool:
        """
        Enroll fingerprint with real-time capture
        
        Args:
            user_id: User identifier
            num_samples: Number of samples to capture
        
        Returns:
            Success status
        """
        logger.info(f"Enrolling fingerprint for {user_id}")
        
        if self.use_fm220u and self.fm220u_auth:
            return self.fm220u_auth.enroll_user(user_id, num_samples)
        
        if self.use_hardware and self.sensor:
            return self._enroll_hardware(user_id, num_samples)
        
        return self._enroll_simulated(user_id)
    
    def _enroll_hardware(self, user_id: str, num_samples: int = 3) -> bool:
        """Enroll using R307/AS608 hardware"""
        try:
            print(f"\\nPlace your finger on the sensor {num_samples} times...")
            
            for i in range(num_samples):
                print(f"\\nSample {i+1}/{num_samples}: Place finger on sensor...")
                
                while not self.sensor.readImage():
                    pass
                
                self.sensor.convertImage(0x01 if i == 0 else 0x02)
                print(f"✓ Sample {i+1} captured")
                
                if i < num_samples - 1:
                    print("Remove finger...")
                    import time
                    time.sleep(2)
            
            self.sensor.createTemplate()
            characteristics = self.sensor.downloadCharacteristics(0x01)
            
            template_data = {
                'user_id': user_id,
                'template': characteristics,
                'enrolled_at': datetime.now().isoformat(),
                'sensor_type': self.sensor_type,
                'hardware': True
            }
            
            template_file = self.template_dir / f"{user_id}.pkl"
            with open(template_file, 'wb') as f:
                pickle.dump(template_data, f)
            
            logger.info(f"✓ Hardware template saved: {template_file}")
            return True
            
        except Exception as e:
            logger.error(f"Hardware enrollment failed: {e}")
            return False
    
    def _enroll_simulated(self, user_id: str) -> bool:
        """Enroll simulated fingerprint template"""
        logger.info(f"Enrolling simulated fingerprint for {user_id}")
        
        template_data = {
            'user_id': user_id,
            'template': hashlib.sha256(f"fingerprint_template_{user_id}".encode()).hexdigest(),
            'enrolled_at': datetime.now().isoformat(),
            'sensor_type': 'simulated',
            'hardware': False
        }
        
        template_file = self.template_dir / f"{user_id}.pkl"
        try:
            with open(template_file, 'wb') as f:
                pickle.dump(template_data, f)
            
            logger.info(f"✓ Simulated template saved: {template_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save template: {e}")
            return False
    
    def _load_template(self, user_id: str) -> Optional[Dict]:
        """Load enrolled template"""
        fm220u_template = self.template_dir / f"{user_id}_fm220u.pkl"
        if fm220u_template.exists():
            try:
                with open(fm220u_template, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                logger.error(f"Failed to load FM220U template: {e}")
        
        template_file = self.template_dir / f"{user_id}.pkl"
        
        if not template_file.exists():
            logger.error(f"Template not found for {user_id}")
            return None
        
        try:
            with open(template_file, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            logger.error(f"Failed to load template: {e}")
            return None
    
    def authenticate(self, user_id: str, auto_approve: bool = True, 
                     timeout: int = 30, use_realtime: bool = False) -> Tuple[bool, str, Dict]:
        """
        Authenticate user via fingerprint
        
        Args:
            user_id: User identifier
            auto_approve: Auto-approve for simulated mode
            timeout: Timeout in seconds
            use_realtime: Force real-time capture (FM220U)
        
        Returns:
            Tuple of (success, fingerprint_token, details)
        """
        logger.info(f"Authenticating fingerprint for: {user_id}")
        start_time = datetime.now()
        
        fm220u_template_path = self.template_dir / f"{user_id}_fm220u.pkl"
        if fm220u_template_path.exists() or (self.use_fm220u and use_realtime):
            if self.fm220u_auth or (self.fm220u_auth is None and FM220U_AVAILABLE):
                if self.fm220u_auth is None:
                    self.fm220u_auth = FM220UAuthenticator()
                
                success, similarity, details = self.fm220u_auth.authenticate(user_id, timeout)
                
                if success:
                    token = hashlib.sha256(
                        f"fm220u_{user_id}_{datetime.now().strftime('%Y%m%d')}".encode()
                    ).hexdigest()
                else:
                    token = ""
                
                details['method'] = 'fm220u_realtime'
                details['elapsed_time'] = (datetime.now() - start_time).total_seconds()
                self._log_authentication(details)
                return success, token, details
        
        template = self._load_template(user_id)
        if not template:
            return False, "", {'error': 'Template not found', 'user_id': user_id}
        
        success = False
        token = ""
        
        if self.use_hardware and self.sensor and template.get('hardware'):
            success, token = self._authenticate_hardware(template)
        else:
            success, token = self._authenticate_simulated(template, auto_approve)
        
        elapsed_time = (datetime.now() - start_time).total_seconds()
        
        details = {
            'user_id': user_id,
            'success': success,
            'method': template.get('sensor_type', 'simulated'),
            'hardware': template.get('hardware', False),
            'elapsed_time': elapsed_time,
            'timestamp': datetime.now().isoformat()
        }
        
        self._log_authentication(details)
        return success, token, details
    
    def _authenticate_hardware(self, template: Dict) -> Tuple[bool, str]:
        """Authenticate using R307/AS608 hardware"""
        try:
            print("\\nPlace finger on sensor for authentication...")
            
            while not self.sensor.readImage():
                pass
            
            self.sensor.convertImage(0x01)
            result = self.sensor.searchTemplate()
            
            if result[0] >= 0:
                token = hashlib.sha256(
                    f"hw_fp_{template['user_id']}_{datetime.now().strftime('%Y%m%d')}".encode()
                ).hexdigest()
                logger.info("✓ Hardware fingerprint authenticated")
                return True, token
            else:
                logger.warning("Hardware fingerprint match failed")
                return False, ""
                
        except Exception as e:
            logger.error(f"Hardware authentication error: {e}")
            return False, ""
    
    def _authenticate_simulated(self, template: Dict, auto_approve: bool) -> Tuple[bool, str]:
        """Authenticate using simulated template"""
        if not auto_approve:
            print("\\n" + "="*70)
            print("👆 FINGERPRINT AUTHENTICATION (SIMULATED)")
            print("="*70)
            response = input("Simulate successful scan? (Enter/fail): ").strip().lower()
            if response == 'fail':
                return False, ""
        
        token = hashlib.sha256(
            f"{template['template']}_{datetime.now().strftime('%Y%m%d')}".encode()
        ).hexdigest()
        
        logger.info("✓ Simulated fingerprint authenticated")
        return True, token
    
    def _log_authentication(self, details: Dict):
        """Log authentication attempt"""
        log_dir = Path("data/logs")
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "auth_logs.txt"
        
        try:
            with open(log_file, 'a') as f:
                f.write(
                    f"{details['timestamp']} | "
                    f"FINGERPRINT | "
                    f"User: {details['user_id']} | "
                    f"Method: {details.get('method', 'unknown')} | "
                    f"Result: {'SUCCESS' if details['success'] else 'FAILED'} | "
                    f"Time: {details['elapsed_time']:.2f}s\\n"
                )
        except Exception as e:
            logger.error(f"Failed to write auth log: {e}")
    
    def get_fingerprint_token(self, user_id: str, auto_approve: bool = True) -> Optional[str]:
        """Quick token retrieval"""
        success, token, _ = self.authenticate(user_id, auto_approve=auto_approve)
        return token if success else None
    
    def is_fm220u_available(self) -> bool:
        """Check if FM220U device is available"""
        if self.fm220u_auth:
            return self.fm220u_auth.verify_device_connected()
        return False


if __name__ == "__main__":
    logger.remove()
    logger.add(
        lambda msg: print(msg, end=""),
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        colorize=True
    )
    
    print("\\n" + "="*70)
    print("👆 FINGERPRINT AUTHENTICATION TEST")
    print("="*70)
    
    use_fm220u = os.getenv('USE_FM220U', 'false').lower() == 'true'
    
    auth = FingerprintAuthenticator(use_fm220u=use_fm220u)
    
    if auth.is_fm220u_available():
        print("\\n✓ FM220U device detected!")
        print("1. Enroll")
        print("2. Authenticate")
        choice = input("Select option (1/2): ").strip()
        
        if choice == '1':
            user_id = input("Enter user ID: ").strip()
            if user_id:
                auth.enroll_fingerprint(user_id)
        elif choice == '2':
            user_id = input("Enter user ID: ").strip()
            if user_id:
                success, token, details = auth.authenticate(user_id, use_realtime=True)
                print(f"\\nResult: {'✓ SUCCESS' if success else '✗ FAILED'}")
                if success:
                    print(f"Similarity: {details.get('similarity', 'N/A')}")
    else:
        print("\\nFM220U not detected. Using simulated mode.")
        user_id = input("Enter user ID: ").strip()
        
        if user_id:
            success, token, details = auth.authenticate(user_id, auto_approve=False)
            print(f"\\nResult: {'✓ SUCCESS' if success else '✗ FAILED'}")
            if success:
                print(f"Token: {token[:32]}...")
    
    auth.close()
