#!/usr/bin/env python3
"""
DEVICE IDENTIFIER - កំណត់អត្តសញ្ញាណឧបករណ៍តាម MAC Address (OUI)
"""

import subprocess
import socket
import json
from datetime import datetime

# MAC OUI Database (ផ្នែកខ្លះ)
OUI_DB = {
    "30:DE:4B": "Huawei Technologies (Router)",
    "94:F8:27": "Tuya Smart (IoT Device)",
    "B8:16:5F": "Espressif (ESP8266/ESP32)",
    "D6:A1:36": "Amazon (Echo/Device)",
    "4A:85:A1": "Unknown Manufacturer",
    "32:38:C6": "Apple (iPhone/iPad/Mac)",
    "FF:FF:FF": "Broadcast",
    "00:00:00": "Unknown"
}

def get_vendor(mac):
    """ទទួលបាន manufacturer ពី MAC address"""
    if not mac or mac == "Unknown":
        return "Unknown"
    prefix = mac[:8]  # First 8 chars (XX:XX:XX)
    return OUI_DB.get(prefix, "Unknown Device")

def get_device_type(vendor):
    """កំណត់ប្រភេទឧបករណ៍"""
    if "Huawei" in vendor:
        return "Router/Network Equipment"
    elif "Tuya" in vendor:
        return "Smart Home Device"
    elif "Espressif" in vendor:
        return "ESP8266/ESP32 IoT"
    elif "Amazon" in vendor:
        return "Amazon Echo/Alexa"
    elif "Apple" in vendor:
        return "Apple Device (iPhone/Mac/iPad)"
    else:
        return "Unknown Device"

print("\n" + "="*60)
print("🔍 DEVICE IDENTIFIER - កំណត់អត្តសញ្ញាណឧបករណ៍តាម MAC")
print("="*60)

# Get local IP
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    local_ip = s.getsockname()[0]
    s.close()
except:
    local_ip = "192.168.1.100"

parts = local_ip.split('.')
network = f"{parts[0]}.{parts[1]}.{parts[2]}"

print(f"📡 Local IP: {local_ip}")
print(f"🌐 Network: {network}.0/24")
print("="*60)

# Get ARP table
result = subprocess.run(["arp", "-a"], capture_output=True, text=True)
lines = result.stdout.split("\n")

devices = []
seen_ips = set()

for line in lines:
    if '(' in line and ')' in line:
        parts = line.split()
        ip = None
        mac = None
        
        for i, part in enumerate(parts):
            if '.' in part and '(' in part:
                ip = part.strip('()')
            if ':' in part and len(part) == 17:
                mac = part.upper()
        
        # រក្សាទុកតែឧបករណ៍ដែលមាន MAC address ពិត
        if ip and mac and ip not in seen_ips and ip != local_ip:
            if not ip.startswith('224.') and not ip.startswith('239.'):
                seen_ips.add(ip)
                
                vendor = get_vendor(mac)
                device_type = get_device_type(vendor)
                
                # Try to get hostname (if available)
                hostname = "Unknown"
                try:
                    hostname = socket.gethostbyaddr(ip)[0]
                except:
                    pass
                
                devices.append({
                    "ip": ip,
                    "hostname": hostname,
                    "mac": mac,
                    "vendor": vendor,
                    "device_type": device_type
                })

print(f"\n✅ Found {len(devices)} real device(s):")
print("="*60)

for d in devices:
    print(f"\n📡 {d['ip']}")
    print(f"   ├─ MAC: {d['mac']}")
    print(f"   ├─ Vendor: {d['vendor']}")
    print(f"   ├─ Type: {d['device_type']}")
    if d['hostname'] != "Unknown":
        print(f"   └─ Hostname: {d['hostname']}")

# Save results
filename = f"identified_devices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(filename, 'w') as f:
    json.dump(devices, f, indent=2)
print(f"\n📁 Results saved to: {filename}")

# Summary
print("\n" + "="*50)
print("📊 SUMMARY")
print("="*50)
for d in devices:
    print(f"  {d['ip']} -> {d['device_type']}")
