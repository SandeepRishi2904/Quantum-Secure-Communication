# Quick Start: Hardware Fingerprint Sensor

## For Users Without Hardware Sensor (Current Setup)

**You can use the system RIGHT NOW without buying anything:**

```bash
# Enroll fingerprints (template mode)
python scripts/enroll_fingerprint_sender.py
python scripts/enroll_fingerprint_receiver.py

# Run application
python -m uvicorn backend.main:app --reload
python -m streamlit run frontend/streamlit_app.py
```

**What happens:** Template-based authentication (deterministic hash matching)

---

## For Users With Hardware Sensor (Real Biometrics)

### 1. Buy Sensor (~$10-20)
- **R307** or **AS608** fingerprint sensor
- Amazon, AliExpress, eBay

### 2. Connect Sensor
- Plug USB-to-TTL adapter into computer
- Check COM port in Device Manager (Windows)

### 3. Configure

**Windows (PowerShell):**
```powershell
$env:USE_HARDWARE_FINGERPRINT="true"
$env:FINGERPRINT_SENSOR_PORT="COM3"  # Change to your port
```

**Linux:**
```bash
export USE_HARDWARE_FINGERPRINT=true
export FINGERPRINT_SENSOR_PORT=/dev/ttyUSB0
```

### 4. Enroll

```bash
python scripts/enroll_fingerprint_sender.py
python scripts/enroll_fingerprint_receiver.py
```

**You'll see:**
```
🔐 Hardware sensor mode: ENABLED
📍 Sensor port: COM3
👆 Place finger on sensor...
```

### 5. Run

```bash
python -m uvicorn backend.main:app --reload
python -m streamlit run frontend/streamlit_app.py
```

**Backend will show:**
```
🔐 Hardware fingerprint sensor mode ENABLED (port: COM3)
✓ Hardware sensor connected
```

---

## Troubleshooting

**Sensor not detected?**
- Check USB connection
- Verify COM port in Device Manager
- Try different USB port

**Permission denied (Linux)?**
```bash
sudo chmod 666 /dev/ttyUSB0
```

**Full guide:** See `docs/HARDWARE_FINGERPRINT_SETUP.md`
