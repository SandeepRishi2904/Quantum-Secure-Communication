# 🔐 QKD Multimodal Secure Communication System

A cutting-edge secure communication platform combining Quantum Key Distribution (BB84), biometric authentication (face + fingerprint), and military-grade encryption.

## 🌟 Key Features

- **BB84 Quantum Key Distribution**: Simulated quantum key exchange protocol
- **Multimodal Biometric Authentication**: 
  - Face recognition (deep learning-based)
  - Windows Hello fingerprint integration
- **Key Fusion Technology**: Combines QKD + Face embeddings + Fingerprint for AES-256 key
- **End-to-End Encryption**: Military-grade AES-256-GCM encryption
- **Real-time Identity Verification**: Live biometric checks during encryption/decryption
- **LAN Communication**: Secure file transfer over local network

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SENDER SIDE                               │
├─────────────────────────────────────────────────────────────┤
│  1. Face Recognition (Live) ──────────┐                     │
│  2. Fingerprint Auth (Windows Hello) ─┼──→ Identity Verified│
│  3. BB84 QKD Key Generation          ─┘                     │
│  4. Key Fusion → AES-256 Key                                │
│  5. File Encryption → Encrypted Payload                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼ (LAN Transfer)
┌─────────────────────────────────────────────────────────────┐
│                   RECEIVER SIDE                              │
├─────────────────────────────────────────────────────────────┤
│  1. Face Recognition (Live) ──────────┐                     │
│  2. Fingerprint Auth (Windows Hello) ─┼──→ Identity Verified│
│  3. BB84 QKD Key Reconstruction      ─┘                     │
│  4. Key Fusion → AES-256 Key                                │
│  5. Payload Decryption → Original File                      │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

- Python 3.9+
- Windows 10/11 (for Windows Hello fingerprint support)
- Webcam (for face recognition)
- Fingerprint sensor (optional, falls back to mock mode)

## 🚀 Installation

### 1. Clone the repository
```bash
git clone <repository-url>
cd QKD_Multimodal_Secure_Communication
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Enroll biometric templates (ONE-TIME SETUP)

**Sender Enrollment:**
```bash
python scripts/enroll_sender.py
```

**Receiver Enrollment:**
```bash
python scripts/enroll_receiver.py
```

## 🎯 Usage

### Start Backend Server
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Launch Frontend UI

**Terminal 1 - Sender:**
```bash
streamlit run frontend/streamlit_app.py -- --mode sender --port 8501
```

**Terminal 2 - Receiver:**
```bash
streamlit run frontend/streamlit_app.py -- --mode receiver --port 8502
```

### Workflow

1. **Sender Side:**
   - Open `http://localhost:8501`
   - Click "Authenticate" (face + fingerprint verification)
   - Upload file to encrypt
   - Click "Encrypt & Send"
   - Share encrypted payload with receiver

2. **Receiver Side:**
   - Open `http://localhost:8502`
   - Click "Authenticate" (face + fingerprint verification)
   - Upload encrypted payload
   - Click "Decrypt File"
   - Download original file

## 🔒 Security Features

### 1. BB84 Quantum Key Distribution
- Simulates quantum key exchange
- Eavesdropping detection through basis mismatch
- Session-based keys (never reused)

### 2. Biometric Authentication
- **Face Recognition:**
  - DeepFace with ArcFace model
  - Liveness detection (future enhancement)
  - Cosine similarity threshold: 0.6
  
- **Fingerprint Authentication:**
  - Windows Hello integration
  - Fallback to simulated mode on non-Windows

### 3. Key Fusion Algorithm
```python
AES_Key = HKDF(
    input_material = QKD_Key || Face_Embedding || Fingerprint_Token,
    salt = random_salt,
    info = "QKD-Biometric-Fusion-v1",
    output_length = 32 bytes
)
```

### 4. Encryption
- AES-256-GCM (Authenticated Encryption)
- Unique nonce per encryption
- Authentication tag for integrity verification

## 📁 Project Structure

```
QKD_Multimodal_Secure_Communication/
│
├── data/
│   ├── face_templates/        # Enrolled face embeddings (encrypted)
│   │   ├── sender.pkl
│   │   └── receiver.pkl
│   └── logs/
│       └── auth_logs.txt      # Authentication audit trail
│
├── backend/
│   ├── main.py               # FastAPI server
│   ├── qkd/
│   │   └── bb84.py           # BB84 protocol implementation
│   ├── crypto/
│   │   └── aes_crypto.py     # AES-256-GCM encryption
│   ├── biometrics/
│   │   ├── face_enroll.py    # Face enrollment
│   │   ├── face_auth.py      # Face verification
│   │   └── fingerprint_auth.py  # Windows Hello integration
│   ├── security/
│   │   └── key_fusion.py     # Multimodal key derivation
│   └── utils/
│       └── validators.py     # Input validation
│
├── frontend/
│   ├── streamlit_app.py      # Main UI
│   └── ui_helpers.py         # UI utilities
│
└── scripts/
    ├── enroll_sender.py      # Sender enrollment script
    └── enroll_receiver.py    # Receiver enrollment script
```

## 🧪 Testing

### Run Unit Tests
```bash
pytest tests/ -v
```

### Test QKD Protocol
```bash
python -m backend.qkd.bb84
```

### Test Biometric Enrollment
```bash
python scripts/enroll_sender.py --test
```

## 🔧 Configuration

Edit `backend/config.py`:

```python
# Biometric thresholds
FACE_SIMILARITY_THRESHOLD = 0.6
FINGERPRINT_TIMEOUT = 30  # seconds

# QKD parameters
QKD_KEY_LENGTH = 256
BB84_ERROR_THRESHOLD = 0.11

# Encryption
AES_KEY_SIZE = 32  # 256 bits
```

## 📊 Performance

- Face Recognition: ~1-2 seconds
- Fingerprint Auth: ~0.5-1 seconds
- BB84 Key Generation: ~0.1 seconds
- File Encryption (1MB): ~50ms
- Total Authentication: ~3-5 seconds

## 🛡️ Security Considerations

### Strengths
✅ Multi-factor authentication (something you are)
✅ Quantum-resistant key derivation
✅ No key storage (derived on-demand)
✅ Session-based keys
✅ Authenticated encryption

### Limitations
⚠️ BB84 is simulated (not true quantum hardware)
⚠️ Face embeddings stored on disk (encrypted)
⚠️ Requires physical presence (biometric auth)

### Future Enhancements
- [ ] Liveness detection for face auth
- [ ] Hardware security module (HSM) integration
- [ ] True quantum key distribution hardware
- [ ] Multi-device support
- [ ] Blockchain audit trail

## 📝 License

MIT License - See LICENSE file for details

## 👥 Contributors

- Your Team Name

## 🆘 Support

For issues and questions:
- Create an issue on GitHub
- Email: support@yourproject.com

## 🙏 Acknowledgments

- DeepFace library for face recognition
- Qiskit for quantum computing inspiration
- FastAPI and Streamlit teams

---

**⚠️ DISCLAIMER:** This is a research/educational project. For production use, consult security experts and use certified quantum hardware.