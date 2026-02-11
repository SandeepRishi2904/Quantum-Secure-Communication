"""
Face Authentication Module

Live face identity verification against enrolled templates.
Uses cosine similarity for matching with configurable threshold.
"""

import numpy as np
from typing import Optional, Dict, Tuple
from pathlib import Path
import cv2
from deepface import DeepFace
from loguru import logger
from datetime import datetime


class FaceAuthenticator:
    """
    Live face authentication system
    
    Verifies identity by comparing live camera capture against enrolled templates.
    """
    
    # Configuration
    MODEL_NAME = "ArcFace"
    DETECTOR_BACKEND = "opencv"
    SIMILARITY_THRESHOLD = 0.6  # Cosine similarity threshold (0-1)
    
    def __init__(self, template_dir: str = "data/face_templates"):
        """
        Initialize face authenticator
        
        Args:
            template_dir: Directory containing enrolled face templates
        """
        self.template_dir = Path(template_dir)
        
        if not self.template_dir.exists():
            logger.warning(f"Template directory does not exist: {self.template_dir}")
            self.template_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Face authenticator initialized. Templates: {self.template_dir}")
    
    def load_template(self, user_id: str) -> Optional[Dict]:
        """
        Load enrolled face template
        
        Args:
            user_id: User identifier
        
        Returns:
            Template dictionary or None if not found
        """
        import pickle
        
        filepath = self.template_dir / f"{user_id}.pkl"
        
        if not filepath.exists():
            logger.error(f"Template not found for user: {user_id}")
            return None
        
        try:
            with open(filepath, 'rb') as f:
                template = pickle.load(f)
            
            logger.debug(f"Template loaded for {user_id}")
            return template
        
        except Exception as e:
            logger.error(f"Failed to load template: {e}")
            return None
    
    def capture_live_face(self, camera_id: int = 0, timeout: int = 30) -> Optional[np.ndarray]:
        """
        Capture live face from camera for authentication
        
        Args:
            camera_id: Camera device ID
            timeout: Maximum time to wait for face capture (seconds)
        
        Returns:
            Captured face image or None
        """
        logger.info("Capturing live face for authentication...")
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            logger.error("Failed to open camera")
            return None
        
        print("\n" + "="*70)
        print("🔐 FACE AUTHENTICATION")
        print("="*70)
        print("Position your face in the camera frame.")
        print("The system will automatically capture when a face is detected.")
        print("Press ESC to cancel.")
        print("="*70 + "\n")
        
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        captured_image = None
        frames_with_face = 0
        required_frames = 5  # Require face detected in multiple frames for stability
        
        start_time = datetime.now()
        
        while True:
            # Check timeout
            if (datetime.now() - start_time).total_seconds() > timeout:
                logger.warning("Face capture timeout")
                break
            
            ret, frame = cap.read()
            if not ret:
                logger.error("Failed to read from camera")
                break
            
            # Detect faces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Draw rectangles and status
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(
                    frame,
                    f"Hold still... ({frames_with_face}/{required_frames})",
                    (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2
                )
            
            # Instructions
            cv2.putText(
                frame,
                "ESC: Cancel",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )
            
            cv2.imshow('Face Authentication - Hold Still', frame)
            
            # Count frames with face
            if len(faces) > 0:
                frames_with_face += 1
                if frames_with_face >= required_frames:
                    captured_image = frame.copy()
                    logger.info("Face captured successfully")
                    break
            else:
                frames_with_face = 0
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                logger.info("Authentication cancelled by user")
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        return captured_image
    
    def extract_embedding(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Extract face embedding from image
        
        Args:
            image: Face image
        
        Returns:
            Face embedding vector or None
        """
        try:
            embeddings = DeepFace.represent(
                img_path=image,
                model_name=self.MODEL_NAME,
                detector_backend=self.DETECTOR_BACKEND,
                enforce_detection=True
            )
            
            if not embeddings:
                logger.error("No face detected")
                return None
            
            embedding = np.array(embeddings[0]['embedding'])
            logger.debug(f"Embedding extracted: shape={embedding.shape}")
            
            return embedding
        
        except Exception as e:
            logger.error(f"Failed to extract embedding: {e}")
            return None
    
    def calculate_similarity(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray
    ) -> float:
        """
        Calculate cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
        
        Returns:
            Cosine similarity score (0-1, higher is more similar)
        """
        # Cosine similarity: (A · B) / (||A|| * ||B||)
        dot_product = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        similarity = dot_product / (norm1 * norm2)
        
        # Convert to 0-1 range (cosine similarity is in [-1, 1])
        similarity = (similarity + 1) / 2
        
        return float(similarity)
    
    def authenticate(
        self, 
        user_id: str, 
        image: Optional[np.ndarray] = None,
        use_camera: bool = True
    ) -> Tuple[bool, float, Dict]:
        """
        Authenticate user by comparing live face against enrolled template
        
        Args:
            user_id: User to authenticate
            image: Face image (if None, captures from camera)
            use_camera: Whether to use camera for live capture
        
        Returns:
            Tuple of (is_authenticated, similarity_score, details)
        """
        logger.info(f"Authenticating user: {user_id}")
        
        # Load enrolled template
        template = self.load_template(user_id)
        if template is None:
            return False, 0.0, {
                'error': 'Template not found',
                'user_id': user_id
            }
        
        enrolled_embedding = template['embedding']
        
        # Get live face image
        if image is None and use_camera:
            image = self.capture_live_face()
            if image is None:
                return False, 0.0, {
                    'error': 'Failed to capture live face',
                    'user_id': user_id
                }
        elif image is None:
            return False, 0.0, {
                'error': 'No image provided',
                'user_id': user_id
            }
        
        # Extract live embedding
        live_embedding = self.extract_embedding(image)
        if live_embedding is None:
            return False, 0.0, {
                'error': 'Failed to extract face embedding',
                'user_id': user_id
            }
        
        # Calculate similarity
        similarity = self.calculate_similarity(enrolled_embedding, live_embedding)
        
        # Determine authentication result
        is_authenticated = similarity >= self.SIMILARITY_THRESHOLD
        
        details = {
            'user_id': user_id,
            'similarity': similarity,
            'threshold': self.SIMILARITY_THRESHOLD,
            'authenticated': is_authenticated,
            'timestamp': datetime.now().isoformat()
        }
        
        if is_authenticated:
            logger.info(
                f"✓ Authentication SUCCESSFUL for {user_id} "
                f"(similarity: {similarity:.4f})"
            )
        else:
            logger.warning(
                f"✗ Authentication FAILED for {user_id} "
                f"(similarity: {similarity:.4f} < threshold: {self.SIMILARITY_THRESHOLD})"
            )
        
        # Log authentication attempt
        self._log_authentication(details)
        
        return is_authenticated, similarity, details
    
    def _log_authentication(self, details: Dict):
        """Log authentication attempt to file"""
        log_dir = Path("data/logs")
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / "auth_logs.txt"
        
        try:
            with open(log_file, 'a') as f:
                f.write(f"{details['timestamp']} | "
                       f"User: {details['user_id']} | "
                       f"Result: {'SUCCESS' if details['authenticated'] else 'FAILED'} | "
                       f"Similarity: {details['similarity']:.4f}\n")
        except Exception as e:
            logger.error(f"Failed to write auth log: {e}")


def demonstrate_authentication():
    """Demonstration of face authentication"""
    print("\n" + "="*70)
    print("🔐 FACE AUTHENTICATION DEMONSTRATION")
    print("="*70)
    
    authenticator = FaceAuthenticator()
    
    user_id = input("\nEnter user ID to authenticate (e.g., 'sender' or 'receiver'): ").strip()
    
    if not user_id:
        print("Error: User ID cannot be empty")
        return
    
    # Authenticate
    is_authenticated, similarity, details = authenticator.authenticate(
        user_id=user_id,
        use_camera=True
    )
    
    print("\n" + "="*70)
    print("AUTHENTICATION RESULT")
    print("="*70)
    print(f"User: {user_id}")
    print(f"Similarity Score: {similarity:.4f}")
    print(f"Threshold: {authenticator.SIMILARITY_THRESHOLD}")
    print(f"Result: {'✓ AUTHENTICATED' if is_authenticated else '✗ REJECTED'}")
    print("="*70)
    
    if is_authenticated:
        print("\n✓ Access granted")
    else:
        print("\n✗ Access denied - Identity verification failed")


if __name__ == "__main__":
    # Configure logger
    logger.remove()
    logger.add(
        lambda msg: print(msg, end=""),
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        colorize=True
    )
    
    demonstrate_authentication()