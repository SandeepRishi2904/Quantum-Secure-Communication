"""
UI Helper Functions

Utility functions for Streamlit frontend.
"""

import streamlit as st
from typing import Optional, Dict, Any
import time


def show_success(message: str, details: Optional[Dict[str, Any]] = None):
    """Display success message with optional details"""
    st.success(f"✅ {message}")
    
    if details:
        with st.expander("View Details"):
            for key, value in details.items():
                st.markdown(f"**{key}:** {value}")


def show_error(message: str, details: Optional[Dict[str, Any]] = None):
    """Display error message with optional details"""
    st.error(f"❌ {message}")
    
    if details:
        with st.expander("View Error Details"):
            for key, value in details.items():
                st.markdown(f"**{key}:** {value}")


def show_info(message: str, icon: str = "ℹ️"):
    """Display info message"""
    st.info(f"{icon} {message}")


def show_warning(message: str):
    """Display warning message"""
    st.warning(f"⚠️ {message}")


def progress_bar(message: str, duration: float = 2.0):
    """Show progress bar with message"""
    progress = st.progress(0)
    status = st.empty()
    
    steps = 100
    for i in range(steps + 1):
        progress.progress(i / steps)
        status.text(f"{message} ({i}%)")
        time.sleep(duration / steps)
    
    status.text(f"{message} (Complete!)")
    time.sleep(0.5)
    progress.empty()
    status.empty()


def format_file_size(bytes_size: int) -> str:
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} TB"


def create_step_indicator(step: int, total_steps: int, step_name: str):
    """Create visual step indicator"""
    progress_percent = (step / total_steps) * 100
    
    st.markdown(f"""
    <div style="
        background-color: #f8f9fa;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        margin: 0.5rem 0;
    ">
        <strong>Step {step}/{total_steps}:</strong> {step_name}
        <div style="
            background-color: #e9ecef;
            border-radius: 4px;
            height: 8px;
            margin-top: 0.5rem;
        ">
            <div style="
                background-color: #1f77b4;
                border-radius: 4px;
                height: 8px;
                width: {progress_percent}%;
            "></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def show_authentication_flow():
    """Show authentication flow diagram"""
    st.markdown("""
    ```
    ┌─────────────────────────────────────────┐
    │     BIOMETRIC AUTHENTICATION FLOW       │
    ├─────────────────────────────────────────┤
    │                                         │
    │  1. Face Recognition (Live Camera)      │
    │     ↓                                   │
    │  2. Similarity Check (Threshold: 0.6)   │
    │     ↓                                   │
    │  3. Fingerprint Scan (Windows Hello)    │
    │     ↓                                   │
    │  4. Multi-Factor Verification           │
    │     ↓                                   │
    │  5. ✓ Access Granted                    │
    │                                         │
    └─────────────────────────────────────────┘
    ```
    """)


def show_encryption_flow():
    """Show encryption flow diagram"""
    st.markdown("""
    ```
    ┌─────────────────────────────────────────┐
    │        ENCRYPTION PROCESS FLOW          │
    ├─────────────────────────────────────────┤
    │                                         │
    │  1. User Authentication                 │
    │     ↓                                   │
    │  2. BB84 QKD Key Generation             │
    │     ↓                                   │
    │  3. Biometric Data Extraction           │
    │     ↓                                   │
    │  4. Key Fusion (QKD + Face + FP)        │
    │     ↓                                   │
    │  5. AES-256-GCM Encryption              │
    │     ↓                                   │
    │  6. ✓ Encrypted Payload Ready           │
    │                                         │
    └─────────────────────────────────────────┘
    ```
    """)


def show_security_features():
    """Display security features"""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 🔐 Quantum Security
        - BB84 Protocol
        - Eavesdrop Detection
        - Session Keys
        """)
    
    with col2:
        st.markdown("""
        ### 👤 Biometric Auth
        - Face Recognition
        - Fingerprint Scan
        - Multi-Factor
        """)
    
    with col3:
        st.markdown("""
        ### 🛡️ Encryption
        - AES-256-GCM
        - Authenticated
        - Tamper-Proof
        """)


def display_key_info(key_hash: str, label: str):
    """Display key information (hash only for security)"""
    st.markdown(f"""
    <div style="
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 4px;
        padding: 0.5rem;
        font-family: monospace;
        font-size: 0.9rem;
    ">
        <strong>{label}:</strong> {key_hash}...
    </div>
    """, unsafe_allow_html=True)


def create_download_section(file_data: bytes, filename: str, description: str):
    """Create styled download section"""
    st.markdown(f"""
    <div style="
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 4px;
        padding: 1rem;
        margin: 1rem 0;
    ">
        <strong>📄 {description}</strong>
    </div>
    """, unsafe_allow_html=True)
    
    st.download_button(
        label=f"⬇️ Download {filename}",
        data=file_data,
        file_name=filename,
        mime="application/octet-stream"
    )


def show_biometric_status(authenticated: bool, similarity_score: Optional[float] = None):
    """Show biometric authentication status"""
    if authenticated:
        st.markdown("""
        <div style="
            background-color: #d4edda;
            border-left: 4px solid #28a745;
            padding: 1rem;
            margin: 1rem 0;
        ">
            <strong>✓ Biometric Authentication Successful</strong>
        """, unsafe_allow_html=True)
        
        if similarity_score:
            st.markdown(f"<p>Face Similarity Score: {similarity_score:.4f}</p>", unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="
            background-color: #f8d7da;
            border-left: 4px solid #dc3545;
            padding: 1rem;
            margin: 1rem 0;
        ">
            <strong>✗ Biometric Authentication Failed</strong>
            <p>Please try again or ensure proper lighting and camera positioning.</p>
        </div>
        """, unsafe_allow_html=True)