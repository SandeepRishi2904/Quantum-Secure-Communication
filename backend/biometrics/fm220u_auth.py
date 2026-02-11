
# Save the FM220U module to a file
"""
FM220U L1 Fingerprint Sensor Integration Module

Real-time fingerprint capture and authentication for Access FM220U L1 device.
Uses PyUSB for direct USB communication.

Device specs:
- Vendor ID: 0x0bca (Access)
- Product ID: 0x0100 or similar for FM220U
- Interface: USB 2.0 HID
- Resolution: 500 DPI
- Image size: 256x360 pixels (typical)
"""

import usb.core
import usb.util
import numpy as np
from typing import Tuple, Optional, Dict
from pathlib import Path
import cv2
from loguru import logger
import hashlib
import pickle
from datetime import datetime
import time


class FM220UDevice:
    """
    Direct USB interface for FM220U L1 fingerprint sensor
    """
    
    # USB Device IDs for FM220U variants
    # Common vendor IDs for fingerprint sensors
    VENDOR_IDS = [
        0x0bca,  # Access Computech
        0x2808,  # Generic fingerprint sensor
        0x1c7a,  # Another common vendor
    ]
    
    # Alternative product IDs to try
    PRODUCT_IDS = [
        0x0100, 0x0101, 0x0102, 0x0200,  # FM220U variants
        0x0001, 0x0002, 0x0003,  # Generic variants
        0x1000, 0x1001,  # Other common IDs
    ]
    
    # Image dimensions
    IMAGE_WIDTH = 256
    IMAGE_HEIGHT = 360
    IMAGE_SIZE = IMAGE_WIDTH * IMAGE_HEIGHT
    
    def __init__(self):
        """Initialize FM220U device connection"""
        self.device = None
        self.interface = 0
        self.endpoint_in = None
        self.endpoint_out = None
        self.is_connected = False
        
    def find_device(self) -> bool:
        """
        Find and connect to FM220U device
        
        Returns:
            True if device found and connected
        """
        try:
            logger.info("Searching for FM220U fingerprint sensor...")
            
            # Try different vendor and product ID combinations
            for vendor_id in self.VENDOR_IDS:
                for product_id in self.PRODUCT_IDS:
                    self.device = usb.core.find(
                        idVendor=vendor_id,
                        idProduct=product_id
                    )
                    if self.device:
                        logger.info(f"✓ Found FM220U device")
                        logger.info(f"  Vendor ID:  0x{vendor_id:04x}")
                        logger.info(f"  Product ID: 0x{product_id:04x}")
                        break
                if self.device:
                    break
            
            if self.device is None:
                logger.error("FM220U device not found. Check USB connection.")
                logger.error("")
                logger.error("Troubleshooting steps:")
                logger.error("  1. Check that the FM220U is connected via USB")
                logger.error("  2. Install WinUSB driver using Zadig (https://zadig.akeo.ie/)")
                logger.error("     - Run Zadig as Administrator")
                logger.error("     - Select your FM220U device")
                logger.error("     - Install WinUSB driver")
                logger.error("  3. Run this script as Administrator")
                logger.error("  4. Run 'python -m scripts.check_usb_devices' to list USB devices")
                logger.error("")
                return False
            
            # Try to detach kernel driver if needed (Linux)
            try:
                if self.device.is_kernel_driver_active(0):
                    logger.info("Detaching kernel driver...")
                    self.device.detach_kernel_driver(0)
            except NotImplementedError:
                # Windows doesn't have kernel drivers to detach
                pass
            except Exception as e:
                logger.warning(f"Could not detach kernel driver: {e}")
            
            # Set configuration
            try:
                self.device.set_configuration()
            except usb.core.USBError as e:
                logger.error(f"Failed to set USB configuration: {e}")
                logger.error("Make sure WinUSB driver is installed (use Zadig)")
                return False
            
            # Get active configuration
            cfg = self.device.get_active_configuration()
            intf = usb.util.find_descriptor(cfg, bInterfaceNumber=self.interface)
            
            if intf is None:
                logger.error("Could not find device interface")
                logger.error("The device may not be properly configured")
                return False
            
            # Find endpoints
            self.endpoint_out = usb.util.find_descriptor(
                intf,
                custom_match=lambda e: 
                    usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_OUT
            )
            
            self.endpoint_in = usb.util.find_descriptor(
                intf,
                custom_match=lambda e: 
                    usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_IN
            )
            
            if not self.endpoint_in or not self.endpoint_out:
                logger.error("Could not find USB endpoints")
                logger.error("The device interface may not be compatible")
                return False
            
            self.is_connected = True
            logger.info("✓ FM220U device connected successfully")
            logger.info(f"  Endpoint IN:  0x{self.endpoint_in.bEndpointAddress:02x}")
            logger.info(f"  Endpoint OUT: 0x{self.endpoint_out.bEndpointAddress:02x}")
            return True
            
        except usb.core.USBError as e:
            logger.error(f"USB Error: {e}")
            logger.error("")
            logger.error("Common causes:")
            logger.error("  • WinUSB driver not installed (use Zadig)")
            logger.error("  • Insufficient permissions (run as Administrator)")
            logger.error("  • Device in use by another program")
            logger.error("  • USB cable or port issue")
            logger.error("")
            return False
        except Exception as e:
            logger.error(f"Error connecting to FM220U: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def disconnect(self):
        """Disconnect from device"""
        if self.device:
            try:
                usb.util.dispose_resources(self.device)
                logger.info("FM220U device disconnected")
            except:
                pass
            finally:
                self.device = None
                self.is_connected = False
    
    def capture_image(self, timeout: int = 30) -> Optional[np.ndarray]:
        """
        Capture fingerprint image from sensor
        
        Args:
            timeout: Maximum time to wait for finger placement (seconds)
        
        Returns:
            Grayscale fingerprint image as numpy array (256x360) or None
        """
        if not self.is_connected:
            logger.error("Device not connected")
            return None
        
        logger.info("Waiting for finger placement...")
        print("\\n" + "="*70)
        print("👆 FM220U FINGERPRINT CAPTURE")
        print("="*70)
        print("Place your finger on the scanner...")
        print("Press Ctrl+C to cancel")
        print("="*70 + "\\n")
        
        start_time = time.time()
        
        try:
            while (time.time() - start_time) < timeout:
                # Check if finger is present
                if self._check_finger_present():
                    logger.info("Finger detected, capturing image...")
                    
                    # Capture image data
                    image_data = self._read_image_data()
                    
                    if image_data is not None:
                        # Convert to numpy array
                        image = np.frombuffer(image_data, dtype=np.uint8)
                        
                        # Reshape to expected dimensions
                        if len(image) >= self.IMAGE_SIZE:
                            image = image[:self.IMAGE_SIZE].reshape(
                                (self.IMAGE_HEIGHT, self.IMAGE_WIDTH)
                            )
                            logger.info(f"✓ Image captured: {image.shape}")
                            return image
                        else:
                            logger.warning(f"Incomplete image data: {len(image)} bytes")
                
                time.sleep(0.1)
            
            logger.warning("Capture timeout - no finger detected")
            return None
            
        except KeyboardInterrupt:
            logger.info("Capture cancelled by user")
            return None
        except Exception as e:
            logger.error(f"Capture error: {e}")
            return None
    
    def _check_finger_present(self) -> bool:
        """Check if finger is present on sensor"""
        try:
            # FM220U specific command
            cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x01, 0x00, 0x05])
            
            self.endpoint_out.write(cmd)
            response = self.device.read(
                self.endpoint_in.bEndpointAddress,
                self.endpoint_in.wMaxPacketSize,
                timeout=1000
            )
            
            if response and len(response) >= 12:
                return response[9] == 0x00
            return False
            
        except:
            return False
    
    def _read_image_data(self) -> Optional[bytes]:
        """Read raw image data from sensor"""
        try:
            cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x0A, 0x00, 0x0E])
            
            self.endpoint_out.write(cmd)
            
            image_data = bytearray()
            bytes_to_read = self.IMAGE_SIZE
            
            while bytes_to_read > 0:
                chunk = self.device.read(
                    self.endpoint_in.bEndpointAddress,
                    min(64, bytes_to_read),
                    timeout=5000
                )
                if not chunk:
                    break
                image_data.extend(chunk)
                bytes_to_read -= len(chunk)
            
            return bytes(image_data) if len(image_data) >= self.IMAGE_SIZE else None
            
        except Exception as e:
            logger.error(f"Error reading image: {e}")
            return None


class FM220UAuthenticator:
    """High-level authenticator using FM220U hardware sensor"""
    
    def __init__(self, template_dir: str = "data/fingerprint_templates"):
        self.template_dir = Path(template_dir)
        self.template_dir.mkdir(parents=True, exist_ok=True)
        self.device = FM220UDevice()
        
        if not self.device.find_device():
            logger.warning("FM220U not connected - will try on first use")
    
    def __del__(self):
        if hasattr(self, 'device') and self.device:
            self.device.disconnect()
    
    def capture_live_print(self, timeout: int = 30) -> Optional[np.ndarray]:
        """Capture live fingerprint"""
        if not self.device.is_connected:
            if not self.device.find_device():
                logger.error("FM220U device not available")
                return None
        
        return self.device.capture_image(timeout)
    
    def extract_features(self, image: np.ndarray) -> Optional[np.ndarray]:
        """Extract fingerprint features"""
        try:
            enhanced = self._enhance_fingerprint(image)
            features = self._extract_minutiae(enhanced)
            return features
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            return None
    
    def _enhance_fingerprint(self, image: np.ndarray) -> np.ndarray:
        """Enhance fingerprint image"""
        normalized = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX)
        blurred = cv2.GaussianBlur(normalized, (5, 5), 0)
        enhanced = cv2.adaptiveThreshold(
            blurred, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            11, 2
        )
        return enhanced
    
    def _extract_minutiae(self, enhanced_image: np.ndarray) -> np.ndarray:
        """Extract minutiae points"""
        from scipy import ndimage
        
        skeleton = ndimage.binary_skeletonize(enhanced_image > 127).astype(np.uint8) * 255
        corners = cv2.goodFeaturesToTrack(skeleton, 100, 0.01, 10)
        
        feature_vector = np.zeros(512, dtype=np.float32)
        
        if corners is not None:
            features = corners.reshape(-1, 2)
            for i, (x, y) in enumerate(features[:256]):
                feature_vector[i*2] = x / self.device.IMAGE_WIDTH
                feature_vector[i*2 + 1] = y / self.device.IMAGE_HEIGHT
        
        return feature_vector
    
    def enroll_user(self, user_id: str, num_samples: int = 3) -> bool:
        """Enroll user with multiple samples"""
        logger.info(f"Starting FM220U enrollment for {user_id}")
        
        templates = []
        print(f"\\nEnrolling {user_id}. Please provide {num_samples} samples.\\n")
        
        for i in range(num_samples):
            print(f"Sample {i+1}/{num_samples}:")
            
            image = self.capture_live_print(timeout=30)
            if image is None:
                logger.error(f"Failed to capture sample {i+1}")
                return False
            
            features = self.extract_features(image)
            if features is None:
                logger.error(f"Failed to extract features from sample {i+1}")
                return False
            
            templates.append(features)
            print(f"✓ Sample {i+1} captured\\n")
            
            if i < num_samples - 1:
                print("Remove finger and place again...\\n")
                time.sleep(2)
        
        avg_template = np.mean(templates, axis=0)
        
        template_data = {
            'user_id': user_id,
            'template': avg_template,
            'samples': num_samples,
            'enrolled_at': datetime.now().isoformat(),
            'device': 'FM220U',
            'version': '1.0'
        }
        
        template_path = self.template_dir / f"{user_id}_fm220u.pkl"
        try:
            with open(template_path, 'wb') as f:
                pickle.dump(template_data, f)
            logger.info(f"✓ Enrollment successful: {template_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save template: {e}")
            return False
    
    def authenticate(self, user_id: str, timeout: int = 30) -> Tuple[bool, float, Dict]:
        """Authenticate user"""
        logger.info(f"Authenticating {user_id} with FM220U")
        
        template_path = self.template_dir / f"{user_id}_fm220u.pkl"
        if not template_path.exists():
            logger.error(f"Template not found for {user_id}")
            return False, 0.0, {'error': 'Template not found'}
        
        try:
            with open(template_path, 'rb') as f:
                enrolled_data = pickle.load(f)
            enrolled_template = enrolled_data['template']
        except Exception as e:
            logger.error(f"Failed to load template: {e}")
            return False, 0.0, {'error': 'Template load failed'}
        
        print("\\n" + "="*70)
        print("🔐 FM220U AUTHENTICATION")
        print("="*70)
        print("Place your finger on the scanner...")
        print("="*70 + "\\n")
        
        live_image = self.capture_live_print(timeout)
        if live_image is None:
            return False, 0.0, {'error': 'Capture failed'}
        
        live_template = self.extract_features(live_image)
        if live_template is None:
            return False, 0.0, {'error': 'Feature extraction failed'}
        
        similarity = self._calculate_similarity(enrolled_template, live_template)
        threshold = 0.75
        is_match = similarity >= threshold
        
        details = {
            'user_id': user_id,
            'similarity': float(similarity),
            'threshold': threshold,
            'device': 'FM220U',
            'timestamp': datetime.now().isoformat()
        }
        
        if is_match:
            logger.info(f"✓ Authentication successful for {user_id}")
        else:
            logger.warning(f"✗ Authentication failed for {user_id}")
        
        return is_match, float(similarity), details
    
    def _calculate_similarity(self, template1: np.ndarray, template2: np.ndarray) -> float:
        """Calculate cosine similarity"""
        dot_product = np.dot(template1, template2)
        norm1 = np.linalg.norm(template1)
        norm2 = np.linalg.norm(template2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        similarity = dot_product / (norm1 * norm2)
        return (similarity + 1) / 2
    
    def verify_device_connected(self) -> bool:
        """Check if device is connected"""
        if not self.device.is_connected:
            return self.device.find_device()
        return True