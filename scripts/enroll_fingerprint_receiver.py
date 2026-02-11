
# Create fixed enroll_fingerprint_receiver.py as well
#!/usr/bin/env python3
"""
Receiver Fingerprint Enrollment Script

Enrolls receiver's fingerprint template for authentication.
Supports FM220U L1 hardware sensor and simulated templates.
"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.biometrics.fingerprint_auth import FingerprintAuthenticator
from loguru import logger


def main():
    """Enroll receiver fingerprint"""
    
    print("\\n" + "="*70)
    print("👆 RECEIVER FINGERPRINT ENROLLMENT")
    print("="*70)
    print("\\nThis is a ONE-TIME setup process.")
    print("You will enroll your fingerprint for identity verification.")
    print("="*70 + "\\n")
    
    # Check for hardware sensor configuration
    use_hardware = os.getenv('USE_HARDWARE_FINGERPRINT', 'false').lower() == 'true'
    use_fm220u = os.getenv('USE_FM220U', 'false').lower() == 'true'
    sensor_port = os.getenv('FINGERPRINT_SENSOR_PORT', 'COM3')
    sensor_type = os.getenv('FINGERPRINT_SENSOR_TYPE', 'auto')
    
    if use_fm220u:
        print(f"🔐 FM220U L1 Real-time fingerprint mode: ENABLED")
        print(f"📍 Device: Access FM220U L1 (USB)")
        print("\\nMake sure your FM220U device is connected via USB!")
    elif use_hardware:
        print(f"🔐 Hardware sensor mode: ENABLED")
        print(f"📍 Sensor type: {sensor_type.upper()}")
        if sensor_type != 'fm220u':
            print(f"📍 Sensor port: {sensor_port}")
        print("\\nMake sure your fingerprint sensor is connected!")
    else:
        print("💻 Template-based mode: ENABLED (no hardware sensor)")
        print("\nTo use FM220U hardware sensor:")
        print("  1. Connect FM220U via USB")
        print("  2. Install WinUSB driver using Zadig")
        print("  3. Set environment variable: USE_FM220U=true")
        print("\nFor detailed setup instructions, see:")
        print("  docs/FM220U_SETUP_GUIDE.md")
    
    print("\n" + "="*70)
    input("Press ENTER to start enrollment...")
    
    # Initialize authenticator
    authenticator = FingerprintAuthenticator(
        use_hardware=use_hardware,
        sensor_port=sensor_port,
        sensor_type=sensor_type,
        use_fm220u=use_fm220u
    )
    
    # Check if FM220U was requested but not available
    if use_fm220u and not authenticator.is_fm220u_available():
        print("\n" + "⚠" * 35)
        print("WARNING: FM220U device requested but not detected!")
        print("⚠" * 35)
        print("\nPossible reasons:")
        print("  • Device not connected via USB")
        print("  • WinUSB driver not installed (use Zadig)")
        print("  • Insufficient permissions (run as Administrator)")
        print("")
        print("TROUBLESHOOTING STEPS:")
        print("  1. Run: python -m scripts.check_usb_devices")
        print("  2. See setup guide: docs/FM220U_SETUP_GUIDE.md")
        print("")
        print("Would you like to:")
        print("  1. Try again (after fixing the issue)")
        print("  2. Continue with SIMULATED mode (recommended for testing)")
        print("  3. Cancel enrollment")
        print("")
        
        choice = input("Enter choice (1/2/3): ").strip()
        
        if choice == "1":
            print("\nPlease fix the FM220U connection and try again.")
            print("Run: $env:USE_FM220U=\"true\"; python -m scripts.enroll_fingerprint_receiver")
            authenticator.close()
            return
        elif choice == "3":
            print("\nEnrollment cancelled.")
            authenticator.close()
            return
        else:
            print("\n" + "="*70)
            print("Continuing with SIMULATED mode...")
            print("="*70)
            use_fm220u = False
            # Reinitialize without FM220U
            authenticator.close()
            authenticator = FingerprintAuthenticator(
                use_hardware=False,
                sensor_port=sensor_port,
                sensor_type='simulated',
                use_fm220u=False
            )

    
    # Check if already enrolled
    user_id = "receiver"
    
    # Check for FM220U template
    fm220u_template = Path("data/fingerprint_templates") / f"{user_id}_fm220u.pkl"
    standard_template = Path("data/fingerprint_templates") / f"{user_id}.pkl"
    
    template_exists = fm220u_template.exists() or standard_template.exists()
    
    if template_exists:
        print(f"\\n⚠️  WARNING: Enrollment already exists for '{user_id}'")
        response = input("Do you want to re-enroll? This will overwrite existing data (yes/no): ")
        
        if response.lower() != 'yes':
            print("\\nEnrollment cancelled.")
            authenticator.close()
            return
    
    # Perform enrollment
    print("\\n" + "-"*70)
    print("FINGERPRINT ENROLLMENT")
    print("-"*70)
    
    # Use the unified enroll_fingerprint method (works for all sensor types)
    success = authenticator.enroll_fingerprint(user_id, num_samples=3)
    
    authenticator.close()
    
    if success:
        print("\\n" + "="*70)
        print("✓ RECEIVER FINGERPRINT ENROLLMENT SUCCESSFUL")
        print("="*70)
        print(f"\\nYour fingerprint template has been saved.")
        
        if use_fm220u and authenticator.is_fm220u_available():
            print(f"Location: {fm220u_template}")
            print("\\n✓ Hardware-based enrollment with FM220U")
        else:
            print(f"Location: {standard_template}")
            print("\\n✓ Template-based enrollment")
        
        print("\\nYou can now use the system as a RECEIVER.")
        print("\\nNext steps:")
        print("  1. Make sure the sender is also enrolled")
        print("  2. Start the backend server: uvicorn backend.main:app")
        print("  3. Launch the frontend: streamlit run frontend/streamlit_app.py")
        print("="*70 + "\\n")
    else:
        print("\\n" + "="*70)
        print("✗ ENROLLMENT FAILED")
        print("="*70)
        print("\\nTroubleshooting:")
        if use_fm220u:
            print("  • Check USB connection")
            print("  • Install WinUSB driver using Zadig")
            print("  • Run as Administrator")
        else:
            print("  • Check sensor connection")
            print("  • Verify sensor port settings")
        print("="*70 + "\\n")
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
        print("\\n\\nEnrollment cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\\n\\n✗ ERROR: {e}")
        logger.exception("Enrollment failed")
        sys.exit(1)

