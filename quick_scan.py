#!/usr/bin/env python3
"""
QUICK SCAN - ស្កេនបន្ថែមនូវ open ports
"""

import subprocess
import socket
import json
from concurrent.futures import ThreadPoolExecutor

print("\n" + "="*50)
print("⚡ QUICK PORT SCAN")
print("="*50)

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

# Get devices from ARP
result = subprocess.run(["arp", "-a"], capture_output=True, text=True)
lines = result.stdout.split("\n")

devices = []
for line in lines:
    if '(' in line and ')' in line:
        parts = line.split()
        ip = None
        mac = None
        for p in parts:
            if '.' in p and '(' in p:
                ip = p.strip('()')
            if ':' in p and len(p) == 17:
                mac = p.upper()
        if ip and mac and ip != local_ip and not ip.startswith('224.'):
            devices.append({"ip": ip, "mac": mac})

print(f"\n📡 Found {len(devices)} device(s) to scan")
print("="*50)

def scan_ports(ip):
    open_ports = []
    common_ports = [22, 80, 443, 445, 3389, 8080]
    for port in common_ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.3)
            result = sock.connect_ex((ip, port))
            sock.close()
            if result == 0:
                open_ports.append(port)
        except:
            pass
    return ip, open_ports

print("\n🔍 Scanning ports...")
results = {}
with ThreadPoolExecutor(max_workers=20) as executor:
    futures = {executor.submit(scan_ports, d['ip']): d for d in devices}
    for future in futures:
        ip, ports = future.result()
        if ports:
            results[ip] = ports
            print(f"  ✅ {ip}: {ports}")

print("\n" + "="*50)
print("📊 RESULTS")
print("="*50)
for ip, ports in results.items():
    print(f"  📡 {ip} -> Open ports: {ports}")
