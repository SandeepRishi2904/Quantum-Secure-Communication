# FM220U Fingerprint Sensor Setup Guide

## 🔍 Problem Diagnosed

The FM220U fingerprint sensor is **not being detected** by your system. The USB device scanner found no USB devices, which indicates one of these issues:

### Possible Causes
1. **Device not connected** - FM220U is not plugged in via USB
2. **WinUSB driver not installed** - Windows cannot communicate with the device
3. **Permission issues** - Need to run as Administrator
4. **Wrong USB port** - Try different USB ports
5. **Device not supported** - The device may have different vendor/product IDs

---

## 📋 STEP-BY-STEP FIX

### Step 1: Physical Connection
- [ ] Connect FM220U fingerprint sensor to USB port
- [ ] Make sure USB cable is working
- [ ] Try different USB ports (USB 2.0 ports work best)
- [ ] Look for LED indicator on the device (if present)

### Step 2: Install WinUSB Driver using Zadig

**CRITICAL:** This is the most important step for Windows!

1. **Download Zadig**
   - Visit: https://zadig.akeo.ie/
   - Download the latest version (zadig-2.8.exe or newer)

2. **Run Zadig as Administrator**
   - Right-click on `zadig.exe`
   - Select "Run as administrator"

3. **Detect the FM220U Device**
   - In Zadig menu: **Options → List All Devices**
   - Look for device name like:
     - "FM220U"
     - "Fingerprint Sensor"
     - "Access" (manufacturer name)
     - Unknown device with similar name

4. **Install WinUSB Driver**
   - Select your FM220U device from the dropdown
   - Make sure the driver selection shows **WinUSB** (not libusb0 or libusbK)
   - Click **"Install Driver"** or **"Replace Driver"**
   - Wait for installation to complete

5. **Verify Installation**
   - Open Device Manager (Win + X → Device Manager)
   - Look under "Universal Serial Bus devices"
   - Should see "FM220U" or similar with no yellow warning icon

### Step 3: Verify Detection

Run the USB device scanner:

```powershell
python -m scripts.check_usb_devices
```

**Expected Output:**
- Should list the FM220U device with:
  - Vendor ID (e.g., 0x0bca, 0x2808, etc.)
  - Product ID (e.g., 0x0100, 0x0200, etc.)
  - Manufacturer name
  - Product name

**If still not detected:**
- Try running PowerShell/Command Prompt as **Administrator**
- Restart the computer after driver installation
- Try a different USB cable
- Check if device works on another computer

### Step 4: Update Device IDs (If Needed)

If the USB scanner detects your device but with different IDs:

1. Note the **Vendor ID** and **Product ID** from scanner output
2. Open `backend/biometrics/fm220u_auth.py`
3. Update the ID lists:

```python
VENDOR_IDS = [
    0x0bca,  # Access Computech
    0x2808,  # Generic fingerprint sensor
    0xYOUR_VENDOR_ID,  # Add your vendor ID here
]

PRODUCT_IDS = [
    0x0100, 0x0101, 0x0102, 0x0200,  # FM220U variants
    0xYOUR_PRODUCT_ID,  # Add your product ID here
]
```

### Step 5: Test Enrollment

Once the device is detected, run enrollment:

```powershell
# Make sure you're in the virtual environment
$env:USE_FM220U="true"
python -m scripts.enroll_fingerprint_sender
```

---

## 🔄 TEMPORARY WORKAROUND: Use Simulated Mode

If you can't get the FM220U working right now, you can **temporarily use simulated mode**:

### Option 1: Remove FM220U Environment Variable

```powershell
# Unset the FM220U flag
$env:USE_FM220U="false"

# Run enrollment in simulated mode
python -m scripts.enroll_fingerprint_sender
```

### Option 2: Let Script Auto-Fallback

The enrollment script now automatically falls back to simulated mode if FM220U is not detected. Just run:

```powershell
python -m scripts.enroll_fingerprint_sender
```

---

## 🔧 TROUBLESHOOTING

### Issue: "No module named 'usb'"
**Solution:**
```powershell
pip install pyusb
```

### Issue: "libusb not found" or "No backend available"
**Solution:** Install libusb backend for Windows
1. Download from: https://github.com/libusb/libusb/releases
2. Extract `libusb-1.0.dll` to:
   - `C:\Windows\System32` (for 64-bit)
   - `C:\Windows\SysWOW64` (for 32-bit)

### Issue: "Access denied" or "Permission denied"
**Solution:**
- Run PowerShell/Command Prompt as **Administrator**
- Make sure no other program is using the device

### Issue: Device detected but "Failed to set USB configuration"
**Solution:**
- Reinstall WinUSB driver using Zadig
- Make sure you selected **WinUSB** (not libusb0 or libusbK)

### Issue: Device works on Linux but not Windows
**Solution:**
- On Linux, you may need to add udev rules
- On Windows, **WinUSB driver is mandatory**

---

## ✅ VERIFICATION CHECKLIST

- [ ] FM220U is physically connected via USB
- [ ] Device appears in Device Manager without errors
- [ ] WinUSB driver is installed (via Zadig)
- [ ] `python -m scripts.check_usb_devices` lists the FM220U
- [ ] PyUSB is installed (`pip install pyusb`)
- [ ] Running script as Administrator (if needed)
- [ ] No other programs are accessing the device

---

## 📞 STILL HAVING ISSUES?

If you've followed all these steps and it still doesn't work:

1. **Verify Device is Working:**
   - Test on another computer
   - Try manufacturer's software (if available)

2. **Check Device Specifications:**
   - Confirm it's actually an FM220U L1 model
   - Some devices may need different drivers

3. **Contact Support:**
   - Check manufacturer documentation
   - Look for specific Windows drivers for your model

---

## 📖 Additional Resources

- **Zadig Official Guide:** https://github.com/pbatard/libwdi/wiki/Zadig
- **PyUSB Documentation:** https://github.com/pyusb/pyusb
- **libusb Windows:** https://libusb.info/

---

**Last Updated:** 2026-02-11
