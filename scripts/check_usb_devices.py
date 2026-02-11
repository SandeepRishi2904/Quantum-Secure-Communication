#!/usr/bin/env python3
"""
USB Device Detection Utility

Lists all connected USB devices to help identify the FM220U fingerprint sensor.
"""

import usb.core
import usb.util

def list_usb_devices():
    """List all connected USB devices"""
    print("\n" + "="*70)
    print("🔍 USB DEVICE SCANNER")
    print("="*70)
    print("\nScanning for connected USB devices...\n")
    
    devices = usb.core.find(find_all=True)
    
    device_list = []
    for device in devices:
        try:
            device_info = {
                'vendor_id': f"0x{device.idVendor:04x}",
                'product_id': f"0x{device.idProduct:04x}",
                'manufacturer': None,
                'product': None,
                'serial': None
            }
            
            try:
                device_info['manufacturer'] = usb.util.get_string(device, device.iManufacturer)
            except:
                pass
            
            try:
                device_info['product'] = usb.util.get_string(device, device.iProduct)
            except:
                pass
            
            try:
                device_info['serial'] = usb.util.get_string(device, device.iSerialNumber)
            except:
                pass
            
            device_list.append(device_info)
        except Exception as e:
            print(f"⚠ Warning: Could not read device info: {e}")
    
    if not device_list:
        print("❌ No USB devices found!")
        print("\nPossible reasons:")
        print("  • No devices connected")
        print("  • Missing USB drivers (install WinUSB via Zadig)")
        print("  • Run as Administrator")
        print("="*70 + "\n")
        return
    
    print(f"Found {len(device_list)} USB device(s):\n")
    print("-" * 70)
    
    for i, dev in enumerate(device_list, 1):
        print(f"\nDevice {i}:")
        print(f"  Vendor ID:     {dev['vendor_id']}")
        print(f"  Product ID:    {dev['product_id']}")
        if dev['manufacturer']:
            print(f"  Manufacturer:  {dev['manufacturer']}")
        if dev['product']:
            print(f"  Product:       {dev['product']}")
        if dev['serial']:
            print(f"  Serial:        {dev['serial']}")
        print("-" * 70)
    
    print("\n💡 INSTRUCTIONS:")
    print("="*70)
    print("1. Look for your FM220U fingerprint sensor in the list above")
    print("2. Note the Vendor ID and Product ID")
    print("3. If it's not listed:")
    print("   • Check USB connection")
    print("   • Install WinUSB driver using Zadig:")
    print("     - Download Zadig from https://zadig.akeo.ie/")
    print("     - Run Zadig as Administrator")
    print("     - Select your FM220U device")
    print("     - Install WinUSB driver")
    print("   • Try running this script as Administrator")
    print("4. Update the Vendor/Product IDs in fm220u_auth.py if needed")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        list_usb_devices()
    except ImportError as e:
        print("\n❌ ERROR: PyUSB not installed!")
        print("\nInstall it with:")
        print("  pip install pyusb")
        print("\nAlso install libusb backend:")
        print("  https://github.com/libusb/libusb/releases")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
