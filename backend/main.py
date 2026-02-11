"""
FastAPI Main Server

Handles authentication, encryption, and decryption endpoints.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional
import base64
import io
from loguru import logger

# Import project modules
from backend.qkd.bb84 import BB84Protocol
from backend.crypto.aes_crypto import AESCrypto, EncryptedPayload
from backend.biometrics.face_auth import FaceAuthenticator
from backend.biometrics.fingerprint_auth import FingerprintAuthenticator
from backend.security.key_fusion import KeyFusion
from backend.utils.validators import validate_user_id, validate_filename, sanitize_filename
import os

# Initialize FastAPI app
app = FastAPI(
    title="QKD Multimodal Secure Communication API",
    description="Quantum-inspired secure communication with biometric authentication",
    version="1.0.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info("Initializing QKD Multimodal Secure Communication System...")

# Initialize components
face_auth = FaceAuthenticator()

# Fingerprint authentication with hardware sensor support
# Configure via environment variables:
# - USE_HARDWARE_FINGERPRINT=true (enable hardware sensor)
# - FINGERPRINT_SENSOR_TYPE=fm220u (sensor type: fm220u, r307, as608, auto)
# - FINGERPRINT_SENSOR_PORT=COM3 (Windows) or /dev/ttyUSB0 (Linux) - for serial sensors only
use_hardware = os.getenv('USE_HARDWARE_FINGERPRINT', 'false').lower() == 'true'
sensor_port = os.getenv('FINGERPRINT_SENSOR_PORT', 'COM3')  # Default COM3 for Windows
sensor_type = os.getenv('FINGERPRINT_SENSOR_TYPE', 'auto')  # Auto-detect by default

if use_hardware:
    logger.info(f"🔐 Hardware fingerprint sensor mode ENABLED")
    logger.info(f"   Sensor type: {sensor_type.upper()}")
    if sensor_type != 'fm220u':
        logger.info(f"   Sensor port: {sensor_port}")
    fingerprint_auth = FingerprintAuthenticator(
        use_hardware=True,
        sensor_port=sensor_port,
        sensor_type=sensor_type
    )
else:
    logger.info("🔐 Template-based fingerprint authentication mode (no hardware sensor)")
    fingerprint_auth = FingerprintAuthenticator()


key_fusion = KeyFusion()

# Pydantic models for request/response
class AuthRequest(BaseModel):
    user_id: str

class AuthResponse(BaseModel):
    success: bool
    user_id: str
    face_similarity: float
    fingerprint_verified: bool
    message: str

class EncryptRequest(BaseModel):
    user_id: str
    filename: str
    file_data_base64: str

class EncryptResponse(BaseModel):
    success: bool
    encrypted_payload_base64: str
    qkd_bases: list
    salt_base64: str  # CRITICAL FIX: Add salt to response
    message: str

class DecryptRequest(BaseModel):
    user_id: str
    encrypted_payload_base64: str
    qkd_bases: list
    salt_base64: str  # CRITICAL FIX: Receive salt from sender

class DecryptResponse(BaseModel):
    success: bool
    filename: str
    file_data_base64: str
    message: str


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "QKD Multimodal Secure Communication API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "authentication": "/api/authenticate",
            "encryption": "/api/encrypt",
            "decryption": "/api/decrypt",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "face_auth": "operational",
            "fingerprint_auth": "operational",
            "qkd": "operational",
            "encryption": "operational"
        }
    }


@app.post("/api/authenticate", response_model=AuthResponse)
async def authenticate_user(request: AuthRequest):
    """
    Authenticate user with face + fingerprint biometrics
    
    This endpoint performs live biometric verification.
    """
    logger.info(f"Authentication request for user: {request.user_id}")
    
    # Validate user ID
    valid, error = validate_user_id(request.user_id)
    if not valid:
        raise HTTPException(status_code=400, detail=error)
    
    try:
        # Step 1: Face authentication
        logger.info("Performing face authentication...")
        face_success, face_similarity, face_details = face_auth.authenticate(
            user_id=request.user_id,
            use_camera=True
        )
        
        if not face_success:
            return AuthResponse(
                success=False,
                user_id=request.user_id,
                face_similarity=face_similarity,
                fingerprint_verified=False,
                message=f"Face authentication failed (similarity: {face_similarity:.4f})"
            )
        
        # Step 2: Fingerprint authentication
        logger.info("Performing fingerprint authentication...")
        fingerprint_success, fingerprint_token, fp_details = fingerprint_auth.authenticate(
            user_id=request.user_id
        )
        
        if not fingerprint_success:
            return AuthResponse(
                success=False,
                user_id=request.user_id,
                face_similarity=face_similarity,
                fingerprint_verified=False,
                message="Fingerprint authentication failed"
            )
        
        # Success
        logger.info(f"✓ Authentication successful for {request.user_id}")
        
        return AuthResponse(
            success=True,
            user_id=request.user_id,
            face_similarity=face_similarity,
            fingerprint_verified=True,
            message="Authentication successful"
        )
    
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/encrypt", response_model=EncryptResponse)
async def encrypt_file(request: EncryptRequest):
    """
    Encrypt file with QKD + biometric key fusion
    
    Process:
    1. Authenticate user (face + fingerprint)
    2. Generate QKD key via BB84
    3. Fuse keys (QKD + face + fingerprint)
    4. Encrypt file with AES-256-GCM
    """
    logger.info(f"Encryption request from user: {request.user_id}")
    
    # Validate inputs
    valid, error = validate_user_id(request.user_id)
    if not valid:
        raise HTTPException(status_code=400, detail=error)
    
    valid, error = validate_filename(request.filename)
    if not valid:
        raise HTTPException(status_code=400, detail=error)
    
    try:
        # Decode file data
        file_data = base64.b64decode(request.file_data_base64)
        logger.info(f"File to encrypt: {request.filename} ({len(file_data)} bytes)")
        
        # Step 1: Authenticate user
        logger.info("Authenticating user for encryption...")
        
        # Face authentication
        face_success, face_similarity, face_details = face_auth.authenticate(
            user_id=request.user_id,
            use_camera=True
        )
        
        if not face_success:
            raise HTTPException(
                status_code=401,
                detail=f"Face authentication failed (similarity: {face_similarity:.4f})"
            )
        
        # Get face embedding
        face_template = face_auth.load_template(request.user_id)
        if not face_template:
            raise HTTPException(status_code=404, detail="Face template not found")
        
        face_embedding = face_template['embedding']
        
        # Fingerprint authentication
        fingerprint_success, fingerprint_token, fp_details = fingerprint_auth.authenticate(
            user_id=request.user_id
        )
        
        if not fingerprint_success:
            raise HTTPException(status_code=401, detail="Fingerprint authentication failed")
        
        logger.info("✓ User authenticated")
        
        # Step 2: Generate QKD key
        logger.info("Generating QKD key via BB84 protocol...")
        bb84 = BB84Protocol(target_key_length=256)
        qkd_result = bb84.run_protocol(eavesdrop_probability=0.0)
        
        if not qkd_result.is_secure:
            raise HTTPException(
                status_code=500,
                detail="QKD protocol failed - possible eavesdropping detected"
            )
        
        qkd_key = qkd_result.shared_key
        logger.info(f"✓ QKD key generated ({len(qkd_key)} bytes)")
        
        # Step 3: Key fusion
        logger.info("Fusing keys (QKD + Face + Fingerprint)...")
        fusion_result = key_fusion.fuse_keys(
            qkd_key=qkd_key,
            face_embedding=face_embedding,
            fingerprint_token=fingerprint_token
        )
        
        if not fusion_result.fusion_successful:
            raise HTTPException(status_code=500, detail="Key fusion failed")
        
        aes_key = fusion_result.aes_key
        salt = fusion_result.salt  # CRITICAL FIX: Save salt for receiver
        logger.info("✓ Key fusion successful")
        
        # Step 4: Encrypt file
        logger.info("Encrypting file with AES-256-GCM...")
        crypto = AESCrypto(key=aes_key)
        encrypted_payload = crypto.encrypt_file(file_data, request.filename)
        
        # Serialize payload
        payload_bytes = encrypted_payload.to_bytes()
        payload_base64 = base64.b64encode(payload_bytes).decode('utf-8')
        salt_base64 = base64.b64encode(salt).decode('utf-8')  # CRITICAL FIX: Encode salt
        
        logger.info(f"✓ File encrypted ({len(payload_bytes)} bytes)")
        
        return EncryptResponse(
            success=True,
            encrypted_payload_base64=payload_base64,
            qkd_bases=qkd_result.alice_bases,
            salt_base64=salt_base64,  # CRITICAL FIX: Return salt to frontend
            message=f"File '{request.filename}' encrypted successfully"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Encryption error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/decrypt", response_model=DecryptResponse)
async def decrypt_file(request: DecryptRequest):
    """
    Decrypt file with QKD + biometric key fusion
    
    Process:
    1. Authenticate user (face + fingerprint)
    2. Reconstruct QKD key using provided bases
    3. Fuse keys (QKD + face + fingerprint)
    4. Decrypt file with AES-256-GCM
    """
    logger.info(f"Decryption request from user: {request.user_id}")
    
    # Validate user ID
    valid, error = validate_user_id(request.user_id)
    if not valid:
        raise HTTPException(status_code=400, detail=error)
    
    try:
        # Step 1: Authenticate user
        logger.info("Authenticating user for decryption...")
        
        # Face authentication
        face_success, face_similarity, face_details = face_auth.authenticate(
            user_id=request.user_id,
            use_camera=True
        )
        
        if not face_success:
            raise HTTPException(
                status_code=401,
                detail=f"Face authentication failed (similarity: {face_similarity:.4f})"
            )
        
        # Get face embedding
        face_template = face_auth.load_template(request.user_id)
        if not face_template:
            raise HTTPException(status_code=404, detail="Face template not found")
        
        face_embedding = face_template['embedding']
        
        # Fingerprint authentication
        fingerprint_success, fingerprint_token, fp_details = fingerprint_auth.authenticate(
            user_id=request.user_id
        )
        
        if not fingerprint_success:
            raise HTTPException(status_code=401, detail="Fingerprint authentication failed")
        
        logger.info("✓ User authenticated")
        
        # Step 2: Reconstruct QKD key
        logger.info("Reconstructing QKD key...")
        bb84 = BB84Protocol(target_key_length=256)
        
        # Simulate key reconstruction with same bases
        # In practice, this would use quantum channel data
        qkd_key = bb84.simulate_key_exchange(
            alice_bases=request.qkd_bases,
            bob_bases=request.qkd_bases  # Receiver uses same bases
        )
        
        logger.info(f"✓ QKD key reconstructed ({len(qkd_key)} bytes)")
        
        # Step 3: Key fusion
        logger.info("Fusing keys (QKD + Face + Fingerprint)...")
        
        # CRITICAL FIX: Use sender's salt from request
        salt = base64.b64decode(request.salt_base64)
        
        fusion_result = key_fusion.fuse_keys(
            qkd_key=qkd_key,
            face_embedding=face_embedding,
            fingerprint_token=fingerprint_token,
            salt=salt  # CRITICAL FIX: Use same salt as sender
        )
        
        if not fusion_result.fusion_successful:
            raise HTTPException(status_code=500, detail="Key fusion failed")
        
        aes_key = fusion_result.aes_key
        logger.info("✓ Key fusion successful")
        
        # Step 4: Decrypt file
        logger.info("Decrypting file...")
        
        # Decode encrypted payload
        payload_bytes = base64.b64decode(request.encrypted_payload_base64)
        encrypted_payload = EncryptedPayload.from_bytes(payload_bytes)
        
        # Decrypt
        crypto = AESCrypto(key=aes_key)
        
        try:
            file_data, filename = crypto.decrypt_file(encrypted_payload)
            
            # Encode file data for response
            file_data_base64 = base64.b64encode(file_data).decode('utf-8')
            
            logger.info(f"✓ File decrypted: {filename} ({len(file_data)} bytes)")
            
            return DecryptResponse(
                success=True,
                filename=filename,
                file_data_base64=file_data_base64,
                message=f"File '{filename}' decrypted successfully"
            )
        
        except Exception as decrypt_error:
            logger.error(f"Decryption failed: {decrypt_error}")
            raise HTTPException(
                status_code=400,
                detail="Decryption failed - wrong key or corrupted data"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Decryption error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("=" * 70)
    logger.info("🚀 QKD Multimodal Secure Communication API Starting...")
    logger.info("=" * 70)
    logger.info("Services:")
    logger.info("  ✓ Face Authentication")
    logger.info("  ✓ Fingerprint Authentication")
    logger.info("  ✓ BB84 QKD Protocol")
    logger.info("  ✓ AES-256-GCM Encryption")
    logger.info("  ✓ Key Fusion")
    logger.info("=" * 70)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down API server...")


if __name__ == "__main__":
    import uvicorn
    
    # Configure logger
    logger.remove()
    logger.add(
        lambda msg: print(msg, end=""),
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        colorize=True
    )
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )