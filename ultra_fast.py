#!/usr/bin/env python3
"""
ULTRA FAST - ស្កេនត្រឹម 1 វិនាទី
"""

import subprocess

print("\n" + "="*50)
print("⚡ ULTRA FAST NETWORK SCAN (1 SECOND)")
print("="*50)

result = subprocess.run(["arp", "-a"], capture_output=True, text=True)

print("\n📡 DEVICES ON YOUR NETWORK:")
print("-"*40)

for line in result.stdout.split("\n"):
    if '(' in line and ')' in line:
        # Extract IP
        start = line.find('(')
        end = line.find(')')
        ip = line[start+1:end]
        
        # Extract MAC
        parts = line.split()
        mac = None
        for p in parts:
            if ':' in p and len(p) == 17:
                mac = p.upper()
        
        if ip and not ip.startswith('224.') and not ip.startswith('239.'):
            print(f"  📡 {ip} - {mac if mac else 'Unknown'}")
