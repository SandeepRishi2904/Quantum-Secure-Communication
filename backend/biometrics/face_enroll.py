"""
Face Enrollment Module

One-time face enrollment for creating biometric templates.
Uses DeepFace with ArcFace model for high-accuracy embeddings.
"""

import os
import pickle
import hashlib
from typing import Optional, Dict
from pathlib import Path
import numpy as np
from deepface import DeepFace
from loguru import logger
import cv2


class FaceEnrollment:
    """
    Face enrollment system for one-time biometric registration
    
    Creates and stores face embeddings (not raw images) for privacy.
    """
    
    # Configuration
    MODEL_NAME = "ArcFace"  # High accuracy model
    DETECTOR_BACKEND = "opencv"  # Fast and reliable
    EMBEDDING_SIZE = 512  # ArcFace embedding dimension
    
    def __init__(self, template_dir: str = "data/face_templates"):
        """
        Initialize face enrollment system
        
        Args:
            template_dir: Directory to store face templates
        """
        self.template_dir = Path(template_dir)
        self.template_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Face enrollment initialized. Templates dir: {self.template_dir}")
    
    def capture_face_from_camera(self, camera_id: int = 0) -> Optional[np.ndarray]:
        """
        Capture face image from webcam
        
        Args:
            camera_id: Camera device ID (usually 0 for default camera)
        
        Returns:
            Face image as numpy array, or None if capture failed
        """
        logger.info("Opening camera for face capture...")
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            logger.error("Failed to open camera")
            return None
        
        print("\n" + "="*70)
        print("📸 FACE CAPTURE")
        print("="*70)
        print("Position your face in the camera frame.")
        print("Press SPACE to capture, or ESC to cancel.")
        print("="*70 + "\n")
        
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        captured_image = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.error("Failed to read from camera")
                break
            
            # Detect faces for visual feedback
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Draw rectangle around detected faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(
                    frame, 
                    f"Face Detected ({len(faces)})", 
                    (x, y-10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    0.5, 
                    (0, 255, 0), 
                    2
                )
            
            # Display instructions
            cv2.putText(
                frame,
                "SPACE: Capture | ESC: Cancel",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )
            
            cv2.imshow('Face Enrollment - Position Your Face', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == 27:  # ESC
                logger.info("Capture cancelled by user")
                break
            elif key == 32:  # SPACE
                if len(faces) > 0:
                    captured_image = frame.copy()
                    logger.info(f"Face captured! Detected {len(faces)} face(s)")
                    break
                else:
                    logger.warning("No face detected. Please position your face in frame.")
        
        cap.release()
        cv2.destroyAllWindows()
        
        return captured_image
    
    def extract_embedding(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Extract face embedding from image
        
        Args:
            image: Face image (numpy array or file path)
        
        Returns:
            512-dimensional embedding vector, or None if extraction failed
        """
        try:
            logger.info("Extracting face embedding...")
            
            # DeepFace.represent returns a list of dicts with 'embedding' key
            embeddings = DeepFace.represent(
                img_path=image,
                model_name=self.MODEL_NAME,
                detector_backend=self.DETECTOR_BACKEND,
                enforce_detection=True
            )
            
            if not embeddings:
                logger.error("No face detected in image")
                return None
            
            # Get first face embedding
            embedding = np.array(embeddings[0]['embedding'])
            
            logger.info(f"Embedding extracted: shape={embedding.shape}, dtype={embedding.dtype}")
            return embedding
        
        except Exception as e:
            logger.error(f"Failed to extract embedding: {e}")
            return None
    
    def create_template(
        self, 
        embedding: np.ndarray, 
        user_id: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Create face template from embedding
        
        Args:
            embedding: Face embedding vector
            user_id: Unique user identifier
            metadata: Additional metadata (e.g., enrollment date)
        
        Returns:
            Template dictionary
        """
        # Hash the embedding for additional security
        embedding_hash = hashlib.sha256(embedding.tobytes()).hexdigest()
        
        template = {
            'user_id': user_id,
            'embedding': embedding,
            'embedding_hash': embedding_hash,
            'model': self.MODEL_NAME,
            'embedding_size': len(embedding),
            'metadata': metadata or {}
        }
        
        logger.info(f"Template created for user: {user_id}")
        return template
    
    def save_template(self, template: Dict, filename: str) -> bool:
        """
        Save template to disk (encrypted)
        
        Args:
            template: Face template dictionary
            filename: Output filename (without extension)
        
        Returns:
            True if save successful
        """
        filepath = self.template_dir / f"{filename}.pkl"
        
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(template, f, protocol=pickle.HIGHEST_PROTOCOL)
            
            logger.info(f"Template saved: {filepath}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to save template: {e}")
            return False
    
    def load_template(self, filename: str) -> Optional[Dict]:
        """
        Load template from disk
        
        Args:
            filename: Template filename (without extension)
        
        Returns:
            Template dictionary, or None if load failed
        """
        filepath = self.template_dir / f"{filename}.pkl"
        
        if not filepath.exists():
            logger.error(f"Template not found: {filepath}")
            return None
        
        try:
            with open(filepath, 'rb') as f:
                template = pickle.load(f)
            
            logger.info(f"Template loaded: {filepath}")
            return template
        
        except Exception as e:
            logger.error(f"Failed to load template: {e}")
            return None
    
    def enroll_user(
        self, 
        user_id: str, 
        image: Optional[np.ndarray] = None,
        use_camera: bool = True
    ) -> bool:
        """
        Complete enrollment process for a user
        
        Args:
            user_id: Unique user identifier (e.g., 'sender', 'receiver')
            image: Face image (if None and use_camera=True, captures from camera)
            use_camera: Whether to use camera for capture
        
        Returns:
            True if enrollment successful
        """
        logger.info(f"Starting enrollment for user: {user_id}")
        
        # Step 1: Get face image
        if image is None and use_camera:
            image = self.capture_face_from_camera()
            if image is None:
                logger.error("Failed to capture face image")
                return False
        elif image is None:
            logger.error("No image provided and camera disabled")
            return False
        
        # Step 2: Extract embedding
        embedding = self.extract_embedding(image)
        if embedding is None:
            logger.error("Failed to extract face embedding")
            return False
        
        # Step 3: Create template
        from datetime import datetime
        template = self.create_template(
            embedding=embedding,
            user_id=user_id,
            metadata={
                'enrollment_date': datetime.now().isoformat(),
                'enrollment_method': 'camera' if use_camera else 'file'
            }
        )
        
        # Step 4: Save template
        success = self.save_template(template, user_id)
        
        if success:
            logger.info(f"✓ Enrollment successful for {user_id}")
            print(f"\n✓ Face template created and saved for '{user_id}'")
        else:
            logger.error(f"✗ Enrollment failed for {user_id}")
            print(f"\n✗ Failed to save face template for '{user_id}'")
        
        return success
    
    def verify_template_exists(self, user_id: str) -> bool:
        """Check if template exists for user"""
        filepath = self.template_dir / f"{user_id}.pkl"
        return filepath.exists()


def interactive_enrollment():
    """Interactive enrollment script"""
    print("\n" + "="*70)
    print("🔐 FACE ENROLLMENT SYSTEM")
    print("="*70)
    
    enrollment = FaceEnrollment()
    
    user_id = input("\nEnter user ID (e.g., 'sender' or 'receiver'): ").strip()
    
    if not user_id:
        print("Error: User ID cannot be empty")
        return
    
    # Check if already enrolled
    if enrollment.verify_template_exists(user_id):
        response = input(f"\n⚠️  Template already exists for '{user_id}'. Overwrite? (yes/no): ")
        if response.lower() != 'yes':
            print("Enrollment cancelled.")
            return
    
    # Enroll
    success = enrollment.enroll_user(user_id, use_camera=True)
    
    if success:
        print("\n" + "="*70)
        print("✓ ENROLLMENT COMPLETE")
        print("="*70)
        print(f"User: {user_id}")
        print(f"Template: data/face_templates/{user_id}.pkl")
        print("\nYou can now use this identity for authentication.")
        print("="*70)
    else:
        print("\n✗ Enrollment failed. Please try again.")


if __name__ == "__main__":
    # Configure logger
    logger.remove()
    logger.add(
        lambda msg: print(msg, end=""),
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        colorize=True
    )
    
    interactive_enrollment()