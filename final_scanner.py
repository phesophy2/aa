#!/usr/bin/env python3
"""
FINAL NETWORK SCANNER - ស្កេនតែឧបករណ៍ដែលមាន MAC address ពិត
"""

import subprocess
import socket
import json
from datetime import datetime

print("\n" + "="*60)
print("🔍 FINAL NETWORK SCANNER - REAL DEVICES ONLY")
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
        hostname = None
        
        for i, part in enumerate(parts):
            if '.' in part and '(' in part:
                ip = part.strip('()')
            if ':' in part and len(part) == 17:
                mac = part.upper()
        
        # រក្សាទុកតែឧបករណ៍ដែលមាន MAC address ពិត (មិនមែន incomplete)
        if ip and mac and ip not in seen_ips and ip != local_ip:
            if not ip.startswith('224.') and not ip.startswith('239.'):
                seen_ips.add(ip)
                
                # Try to get hostname
                try:
                    hostname = socket.gethostbyaddr(ip)[0]
                    if hostname.endswith('.local'):
                        hostname = hostname
                except:
                    hostname = "Unknown"
                
                # Try to get hostname from ARP line
                if hostname == "Unknown":
                    for part in parts:
                        if '.local' in part:
                            hostname = part
                            break
                
                devices.append({
                    "ip": ip,
                    "hostname": hostname,
                    "mac": mac
                })

print(f"\n✅ Found {len(devices)} real device(s):")
print("="*50)

for d in devices:
    print(f"\n📡 {d['ip']}")
    print(f"   ├─ Hostname: {d['hostname']}")
    print(f"   └─ MAC: {d['mac']}")

# Save results
filename = f"real_devices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(filename, 'w') as f:
    json.dump(devices, f, indent=2)
print(f"\n📁 Results saved to: {filename}")

# Summary
print("\n" + "="*50)
print("📊 SUMMARY")
print("="*50)
print(f"  Total real devices: {len(devices)}")
if devices:
    print(f"  Devices with hostname: {len([d for d in devices if d['hostname'] != 'Unknown'])}")
