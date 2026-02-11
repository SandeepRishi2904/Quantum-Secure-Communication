"""
Streamlit Frontend UI - IMPROVED VERSION

Main interface for sender and receiver operations.
Fixed: Better fingerprint authentication feedback and flow.
"""

import streamlit as st
import requests
import base64
import json
from pathlib import Path
import sys
from io import BytesIO
import time

# Page configuration
st.set_page_config(
    page_title="QKD Secure Communication",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API configuration
API_BASE_URL = "http://localhost:8000"

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #2c3e50;
        margin-top: 1rem;
    }
    .status-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
    }
</style>
""", unsafe_allow_html=True)


def check_api_health():
    """Check if backend API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def authenticate_user(user_id: str):
    """Authenticate user via API"""
    try:
        # Create progress indicator
        progress_container = st.empty()
        status_container = st.empty()
        
        with progress_container:
            with st.spinner("🔐 Performing biometric authentication..."):
                status_container.info("👤 **Step 1/2:** Face recognition in progress...")
                time.sleep(0.5)  # Brief pause for UI feedback
                
                response = requests.post(
                    f"{API_BASE_URL}/api/authenticate",
                    json={"user_id": user_id},
                    timeout=60
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Show intermediate status
                    if data['success']:
                        status_container.success("✓ **Step 1/2:** Face recognized!")
                        time.sleep(0.5)
                        status_container.info("👆 **Step 2/2:** Fingerprint verification in progress...")
                        time.sleep(0.5)
                        status_container.success("✓ **Step 2/2:** Fingerprint verified!")
                    
                    return data['success'], data
                else:
                    return False, {"message": "Authentication failed"}
        
    except Exception as e:
        return False, {"message": f"Error: {str(e)}"}
    finally:
        progress_container.empty()


def encrypt_file(user_id: str, filename: str, file_data: bytes):
    """Encrypt file via API"""
    try:
        file_data_base64 = base64.b64encode(file_data).decode('utf-8')
        
        progress_container = st.empty()
        status_container = st.empty()
        
        with progress_container:
            with st.spinner("🔐 Encrypting file..."):
                # Show steps
                status_container.info("👤 **Step 1/4:** Authenticating...")
                time.sleep(0.3)
                status_container.info("🔮 **Step 2/4:** Generating quantum key...")
                time.sleep(0.3)
                status_container.info("🔑 **Step 3/4:** Fusing biometric keys...")
                time.sleep(0.3)
                status_container.info("🔒 **Step 4/4:** Encrypting with AES-256...")
                
                response = requests.post(
                    f"{API_BASE_URL}/api/encrypt",
                    json={
                        "user_id": user_id,
                        "filename": filename,
                        "file_data_base64": file_data_base64
                    },
                    timeout=120
                )
                
                if response.status_code == 200:
                    result = response.json()
                    # Ensure salt_base64 is included in response
                    if 'salt_base64' not in result:
                        return False, {"message": "Server error: salt_base64 missing from response"}
                    status_container.success("✓ All steps completed!")
                    time.sleep(0.5)
                    return True, result
                else:
                    return False, {"message": f"Encryption failed: {response.text}"}
        
    except Exception as e:
        return False, {"message": f"Error: {str(e)}"}
    finally:
        progress_container.empty()


def decrypt_file(user_id: str, encrypted_payload_base64: str, qkd_bases: list, salt_base64: str):
    """Decrypt file via API"""
    try:
        progress_container = st.empty()
        status_container = st.empty()
        
        with progress_container:
            with st.spinner("🔓 Decrypting file..."):
                status_container.info("👤 **Step 1/4:** Authenticating...")
                time.sleep(0.3)
                status_container.info("🔮 **Step 2/4:** Reconstructing quantum key...")
                time.sleep(0.3)
                status_container.info("🔑 **Step 3/4:** Fusing biometric keys...")
                time.sleep(0.3)
                status_container.info("🔓 **Step 4/4:** Decrypting...")
                
                response = requests.post(
                    f"{API_BASE_URL}/api/decrypt",
                    json={
                        "user_id": user_id,
                        "encrypted_payload_base64": encrypted_payload_base64,
                        "qkd_bases": qkd_bases,
                        "salt_base64": salt_base64  # CRITICAL: Pass salt from sender
                    },
                    timeout=120
                )
                
                if response.status_code == 200:
                    status_container.success("✓ All steps completed!")
                    time.sleep(0.5)
                    return True, response.json()
                else:
                    return False, {"message": f"Decryption failed: {response.text}"}
        
    except Exception as e:
        return False, {"message": f"Error: {str(e)}"}
    finally:
        progress_container.empty()


def sender_interface():
    """Sender UI"""
    st.markdown('<div class="main-header">📤 SENDER - Secure File Encryption</div>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'sender_authenticated' not in st.session_state:
        st.session_state.sender_authenticated = False
    if 'encrypted_data' not in st.session_state:
        st.session_state.encrypted_data = None
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔐 Sender Panel")
        st.markdown("---")
        
        if st.session_state.sender_authenticated:
            st.success("✅ Authenticated")
            if st.button("🔓 Logout"):
                st.session_state.sender_authenticated = False
                st.session_state.encrypted_data = None
                st.rerun()
        else:
            st.warning("⚠️ Not Authenticated")
        
        st.markdown("---")
        st.markdown("**Steps:**")
        st.markdown("1. Authenticate (Face + Fingerprint)")
        st.markdown("2. Upload file")
        st.markdown("3. Encrypt")
        st.markdown("4. Share with receiver")
        
        st.markdown("---")
        st.markdown("**ℹ️ Fingerprint Info:**")
        st.info("👆 Fingerprint authentication uses your enrolled template. If hardware sensor is connected, place your finger on the sensor when prompted.")
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="sub-header">Step 1: Authentication</div>', unsafe_allow_html=True)
        
        if not st.session_state.sender_authenticated:
            st.markdown("""
            <div class="info-box">
                🔑 <strong>Multi-Factor Authentication</strong><br>
                • Face recognition (webcam)<br>
                • Fingerprint verification (template-based)
            </div>
            """, unsafe_allow_html=True)
            
            user_id = st.text_input("User ID", value="sender", key="sender_user_id")
            
            if st.button("🔐 Authenticate", key="sender_auth_btn", type="primary"):
                success, result = authenticate_user(user_id)
                
                if success:
                    st.session_state.sender_authenticated = True
                    st.success(f"✅ {result['message']}")
                    st.markdown(f"**Face Similarity:** {result['face_similarity']:.4f}")
                    st.markdown(f"**Fingerprint:** ✓ Verified")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"❌ {result['message']}")
        else:
            st.markdown("""
            <div class="success-box">
                ✅ <strong>Authentication Successful</strong><br>
                User: <strong>sender</strong><br>
                • Face: ✓ Verified<br>
                • Fingerprint: ✓ Verified
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="sub-header">Step 2: Upload & Encrypt</div>', unsafe_allow_html=True)
        
        if st.session_state.sender_authenticated:
            uploaded_file = st.file_uploader(
                "Choose file to encrypt",
                key="sender_file_upload"
            )
            
            if uploaded_file is not None:
                st.info(f"📄 File: {uploaded_file.name} ({uploaded_file.size} bytes)")
                
                if st.button("🔒 Encrypt File", key="sender_encrypt_btn", type="primary"):
                    file_data = uploaded_file.read()
                    
                    success, result = encrypt_file(
                        user_id="sender",
                        filename=uploaded_file.name,
                        file_data=file_data
                    )
                    
                    if success:
                        st.session_state.encrypted_data = result
                        st.success(f"✅ {result['message']}")
                        st.rerun()
                    else:
                        st.error(f"❌ {result['message']}")
        else:
            st.warning("⚠️ Please authenticate first")
    
    # Display encrypted payload
    if st.session_state.encrypted_data:
        st.markdown("---")
        st.markdown('<div class="sub-header">Step 3: Encrypted Payload</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.success("✅ File encrypted successfully!")
            
            # Show payload info
            payload_size = len(st.session_state.encrypted_data['encrypted_payload_base64'])
            st.info(f"📦 Encrypted payload size: {payload_size} characters")
            
            # Download encrypted payload
            payload_json = json.dumps(st.session_state.encrypted_data, indent=2)
            st.download_button(
                label="⬇️ Download Encrypted Payload (JSON)",
                data=payload_json,
                file_name="encrypted_payload.json",
                mime="application/json",
                type="primary"
            )
            
            # Show QKD bases (first 20)
            with st.expander("🔮 View QKD Bases (first 20)"):
                bases_sample = st.session_state.encrypted_data['qkd_bases'][:20]
                st.code(str(bases_sample), language="python")
        
        with col2:
            st.markdown("""
            <div class="info-box">
                <strong>📋 Next Steps:</strong><br>
                1. Download JSON file<br>
                2. Share with receiver<br>
                3. Receiver decrypts with biometrics
            </div>
            """, unsafe_allow_html=True)


def receiver_interface():
    """Receiver UI"""
    st.markdown('<div class="main-header">📥 RECEIVER - Secure File Decryption</div>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'receiver_authenticated' not in st.session_state:
        st.session_state.receiver_authenticated = False
    if 'decrypted_data' not in st.session_state:
        st.session_state.decrypted_data = None
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔐 Receiver Panel")
        st.markdown("---")
        
        if st.session_state.receiver_authenticated:
            st.success("✅ Authenticated")
            if st.button("🔓 Logout"):
                st.session_state.receiver_authenticated = False
                st.session_state.decrypted_data = None
                st.rerun()
        else:
            st.warning("⚠️ Not Authenticated")
        
        st.markdown("---")
        st.markdown("**Steps:**")
        st.markdown("1. Authenticate (Face + Fingerprint)")
        st.markdown("2. Upload encrypted payload")
        st.markdown("3. Decrypt")
        st.markdown("4. Download file")
        
        st.markdown("---")
        st.markdown("**ℹ️ Fingerprint Info:**")
        st.info("👆 Fingerprint authentication uses your enrolled template. If hardware sensor is connected, place your finger on the sensor when prompted.")
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="sub-header">Step 1: Authentication</div>', unsafe_allow_html=True)
        
        if not st.session_state.receiver_authenticated:
            st.markdown("""
            <div class="info-box">
                🔑 <strong>Multi-Factor Authentication</strong><br>
                • Face recognition (webcam)<br>
                • Fingerprint verification (template-based)
            </div>
            """, unsafe_allow_html=True)
            
            user_id = st.text_input("User ID", value="Receiver", key="receiver_user_id")
            
            if st.button("🔐 Authenticate", key="receiver_auth_btn", type="primary"):
                success, result = authenticate_user(user_id)
                
                if success:
                    st.session_state.receiver_authenticated = True
                    st.success(f"✅ {result['message']}")
                    st.markdown(f"**Face Similarity:** {result['face_similarity']:.4f}")
                    st.markdown(f"**Fingerprint:** ✓ Verified")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"❌ {result['message']}")
        else:
            st.markdown("""
            <div class="success-box">
                ✅ <strong>Authentication Successful</strong><br>
                User: <strong>receiver</strong><br>
                • Face: ✓ Verified<br>
                • Fingerprint: ✓ Verified
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="sub-header">Step 2: Upload & Decrypt</div>', unsafe_allow_html=True)
        
        if st.session_state.receiver_authenticated:
            uploaded_payload = st.file_uploader(
                "Upload encrypted payload (JSON)",
                type=['json'],
                key="receiver_payload_upload"
            )
            
            if uploaded_payload is not None:
                try:
                    payload_data = json.load(uploaded_payload)
                    
                    st.info("📦 Encrypted payload loaded")
                    st.markdown(f"**Payload size:** {len(payload_data['encrypted_payload_base64'])} chars")
                    
                    if st.button("🔓 Decrypt File", key="receiver_decrypt_btn", type="primary"):
                        # Validate payload has required fields
                        if 'salt_base64' not in payload_data:
                            st.error("❌ Invalid payload: missing salt_base64. Please use a payload from the updated system.")
                        else:
                            success, result = decrypt_file(
                                user_id="receiver",
                                encrypted_payload_base64=payload_data['encrypted_payload_base64'],
                                qkd_bases=payload_data['qkd_bases'],
                                salt_base64=payload_data['salt_base64']  # CRITICAL: Pass salt to backend
                            )
                            
                            if success:
                                st.session_state.decrypted_data = result
                                st.success(f"✅ {result['message']}")
                                st.rerun()
                            else:
                                st.error(f"❌ {result['message']}")
                
                except Exception as e:
                    st.error(f"❌ Invalid payload file: {str(e)}")
        else:
            st.warning("⚠️ Please authenticate first")
    
    # Display decrypted file
    if st.session_state.decrypted_data:
        st.markdown("---")
        st.markdown('<div class="sub-header">Step 3: Decrypted File</div>', unsafe_allow_html=True)
        
        st.success("✅ File decrypted successfully!")
        
        filename = st.session_state.decrypted_data['filename']
        file_data_base64 = st.session_state.decrypted_data['file_data_base64']
        file_data = base64.b64decode(file_data_base64)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.info(f"📄 **Filename:** {filename}")
            st.info(f"📊 **Size:** {len(file_data)} bytes")
            
            # Download button
            st.download_button(
                label=f"⬇️ Download {filename}",
                data=file_data,
                file_name=filename,
                mime="application/octet-stream",
                type="primary"
            )
        
        with col2:
            st.markdown("""
            <div class="success-box">
                <strong>✅ Verified:</strong><br>
                • QKD key reconstructed<br>
                • Biometrics matched<br>
                • Integrity verified
            </div>
            """, unsafe_allow_html=True)


def main():
    """Main application"""
    
    # Check API health
    api_healthy = check_api_health()
    
    if not api_healthy:
        st.error("❌ Backend API is not running!")
        st.markdown("**Please start the backend server:**")
        st.code("uvicorn backend.main:app --host 0.0.0.0 --port 8000", language="bash")
        return
    
    # Mode selection
    st.sidebar.markdown("# 🔐 QKD Secure Communication")
    st.sidebar.markdown("---")
    
    mode = st.sidebar.radio(
        "Select Mode:",
        ["📤 Sender", "📥 Receiver"],
        key="mode_selector"
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### System Status")
    st.sidebar.success("✅ Backend API Online")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.markdown("""
    **QKD Multimodal Secure Communication**
    
    - BB84 Quantum Key Distribution
    - Face Recognition (ArcFace)
    - Fingerprint Auth (Hardware/Template-based)
    - AES-256-GCM Encryption
    """)
    
    # Route to appropriate interface
    if mode == "📤 Sender":
        sender_interface()
    else:
        receiver_interface()


if __name__ == "__main__":
    main()
