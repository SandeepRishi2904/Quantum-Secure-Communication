#!/usr/bin/env python3
"""
Receiver Enrollment Script

One-time enrollment for receiver's biometric templates.
Run this script once before using the system.
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from backend.biometrics.face_enroll import FaceEnrollment
from loguru import logger


def main():
    """Run receiver enrollment"""
    
    print("\n" + "="*70)
    print("🔐 RECEIVER BIOMETRIC ENROLLMENT")
    print("="*70)
    print("\nThis is a ONE-TIME setup process.")
    print("You will enroll your face for identity verification.")
    print("\nMake sure:")
    print("  - Your webcam is connected and working")
    print("  - You are in a well-lit environment")
    print("  - Your face is clearly visible")
    print("="*70 + "\n")
    
    input("Press ENTER to start enrollment...")
    
    # Initialize enrollment system
    enrollment = FaceEnrollment()
    
    # Check if already enrolled
    user_id = "receiver"
    if enrollment.verify_template_exists(user_id):
        print(f"\n⚠️  WARNING: Enrollment already exists for '{user_id}'")
        response = input("Do you want to re-enroll? This will overwrite existing data (yes/no): ")
        
        if response.lower() != 'yes':
            print("\nEnrollment cancelled.")
            return
    
    # Perform enrollment
    print("\n" + "-"*70)
    print("FACE ENROLLMENT")
    print("-"*70)
    
    success = enrollment.enroll_user(user_id=user_id, use_camera=True)
    
    if success:
        print("\n" + "="*70)
        print("✓ RECEIVER ENROLLMENT SUCCESSFUL")
        print("="*70)
        print(f"\nYour face template has been saved.")
        print(f"Location: data/face_templates/{user_id}.pkl")
        print("\nYou can now use the system as a RECEIVER.")
        print("\nNext steps:")
        print("  1. Make sure the sender is also enrolled")
        print("  2. Start the backend server: uvicorn backend.main:app")
        print("  3. Launch the frontend: streamlit run frontend/streamlit_app.py")
        print("="*70 + "\n")
    else:
        print("\n" + "="*70)
        print("✗ ENROLLMENT FAILED")
        print("="*70)
        print("\nPlease try again and ensure:")
        print("  - Your webcam is working")
        print("  - Your face is clearly visible")
        print("  - There is adequate lighting")
        print("="*70 + "\n")
        sys.exit(1)


if __name__ == "__main__":
    # Configure logger
    logger.remove()
    logger.add(
        lambda msg: print(msg, end=""),
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        colorize=True
    )
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nEnrollment cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n✗ ERROR: {e}")
        logger.exception("Enrollment failed")
        sys.exit(1)