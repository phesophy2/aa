#!/usr/bin/env python3
"""
ADVANCED NETWORK SCANNER - FIXED VERSION
ស្កេនរកឧបករណ៍ទាំងអស់ និងទទួលបាន Hostname ពិតប្រាកដ
"""

import socket
import subprocess
import sys
import json
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

class NetworkScanner:
    def __init__(self):
        self.devices = []
        self.local_ip = None
        self.network = None

    def get_local_ip(self):
        """ទាញយក IP របស់ម៉ាស៊ីនបច្ចុប្បន្ន"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            self.local_ip = s.getsockname()[0]
            s.close()
        except:
            result = subprocess.run(["ifconfig", "en0"], capture_output=True, text=True)
            for line in result.stdout.split("\n"):
                if "inet " in line and "127.0.0.1" not in line:
                    self.local_ip = line.strip().split()[1]
                    break
        if not self.local_ip:
            self.local_ip = "192.168.1.100"
        
        parts = self.local_ip.split('.')
        self.network = f"{parts[0]}.{parts[1]}.{parts[2]}"
        return self.local_ip

    def get_hostname_by_dns(self, ip):
        """ទទួលបាន hostname ដោយ DNS reverse lookup"""
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            if hostname and not hostname.startswith('ip-') and not hostname.startswith('unix-'):
                return hostname
        except:
            pass
        return None

    def get_hostname_by_mdns(self, ip):
        """ទទួលបាន hostname ដោយ mDNS (Bonjour) - macOS"""
        try:
            result = subprocess.run(["dns-sd", "-G", "v4", ip], capture_output=True, text=True, timeout=3)
            for line in result.stdout.split("\n"):
                if ip in line and '.local' in line:
                    parts = line.split()
                    for part in parts:
                        if '.local' in part:
                            return part
        except:
            pass
        return None

    def get_hostname_by_smb(self, ip):
        """ពិនិត្យមើលថាតើ port 445 (SMB) បើក ដើម្បីសន្និដ្ឋានថាជា Windows"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex((ip, 445))
            sock.close()
            if result == 0:
                return "Windows-PC"
        except:
            pass
        return None

    def get_hostname_by_http(self, ip):
        """ពិនិត្យ HTTP header ដើម្បីទទួលបាន hostname"""
        try:
            import requests
            url = f"http://{ip}/"
            response = requests.get(url, timeout=2, verify=False)
            server = response.headers.get('Server', '')
            if server:
                return f"WebServer-{server[:20]}"
        except:
            pass
        return None

    def get_hostname(self, ip):
        """ព្យាយាមគ្រប់មធ្យោបាយដើម្បីទទួលបាន hostname"""
        # Method 1: DNS
        hostname = self.get_hostname_by_dns(ip)
        if hostname:
            return hostname
        
        # Method 2: mDNS (Bonjour)
        hostname = self.get_hostname_by_mdns(ip)
        if hostname:
            return hostname
        
        # Method 3: Check SMB (Windows)
        hostname = self.get_hostname_by_smb(ip)
        if hostname:
            return hostname
        
        # Method 4: Check HTTP
        hostname = self.get_hostname_by_http(ip)
        if hostname:
            return hostname
        
        return "Unknown"

    def get_mac_address(self, ip):
        """ទទួលបាន MAC address ពី ARP table"""
        try:
            result = subprocess.run(["arp", "-n", ip], capture_output=True, text=True)
            for line in result.stdout.split("\n"):
                if ip in line and 'at' in line:
                    parts = line.split()
                    for part in parts:
                        if ':' in part and len(part) == 17:
                            return part.upper()
        except:
            pass
        return "Unknown"

    def scan_ports(self, ip):
        """ស្កេន common ports"""
        common_ports = [22, 80, 443, 445, 3389, 5900, 8080, 8443]
        open_ports = []
        
        for port in common_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                result = sock.connect_ex((ip, port))
                sock.close()
                if result == 0:
                    open_ports.append(port)
            except:
                pass
        return open_ports

    def scan_network(self):
        """ស្កេនបណ្តាញទាំងមូលដោយប្រើ ARP table"""
        print("\n🔍 Scanning network for devices...")
        
        # Get ARP table
        result = subprocess.run(["arp", "-a"], capture_output=True, text=True)
        lines = result.stdout.split("\n")
        
        devices_data = {}
        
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
                
                if ip and ip != self.local_ip:
                    if ip not in devices_data:
                        devices_data[ip] = {"ip": ip, "mac": mac}
        
        # Get list of IPs from ARP
        active_ips = list(devices_data.keys())
        
        # Also scan common IPs
        for i in range(1, 255):
            ip = f"{self.network}.{i}"
            if ip not in devices_data and ip != self.local_ip:
                # Quick ping test
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.1)
                    result = sock.connect_ex((ip, 22))
                    sock.close()
                    if result == 0:
                        devices_data[ip] = {"ip": ip, "mac": "Unknown"}
                except:
                    pass
        
        print(f"\n📊 Gathering details for {len(devices_data)} devices...")
        
        # Get details for each device
        devices = []
        
        for ip, data in devices_data.items():
            print(f"   🔍 Processing: {ip}")
            
            hostname = self.get_hostname(ip)
            mac = data.get("mac") if data.get("mac") else self.get_mac_address(ip)
            ports = self.scan_ports(ip)
            
            devices.append({
                "ip": ip,
                "hostname": hostname,
                "mac": mac,
                "open_ports": ports
            })
        
        # Sort by IP
        devices.sort(key=lambda x: [int(p) for p in x['ip'].split('.')])
        
        return devices

    def print_results(self, devices):
        """បង្ហាញលទ្ធផល"""
        print("\n" + "="*70)
        print("📊 NETWORK SCAN RESULTS")
        print("="*70)
        print(f"  Local IP: {self.local_ip}")
        print(f"  Network: {self.network}.0/24")
        print(f"  Total devices found: {len(devices)}")
        print("="*70)
        
        for d in devices:
            print(f"\n📡 {d['ip']}")
            print(f"   ├─ Hostname: {d['hostname']}")
            print(f"   ├─ MAC: {d['mac']}")
            if d['open_ports']:
                print(f"   └─ Open Ports: {d['open_ports']}")
            else:
                print(f"   └─ Open Ports: None")
        
        # Save to file
        filename = f"network_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(devices, f, indent=2)
        print(f"\n📁 Results saved to: {filename}")

    def run(self):
        """មុខងារសំខាន់"""
        print("\n" + "="*70)
        print("🔍 ADVANCED NETWORK SCANNER - FULL DEVICE DISCOVERY")
        print("="*70)
        
        self.get_local_ip()
        print(f"📡 Local IP: {self.local_ip}")
        print(f"🌐 Network: {self.network}.0/24")
        print("="*50)
        
        devices = self.scan_network()
        self.print_results(devices)
        
        return devices

def main():
    scanner = NetworkScanner()
    scanner.run()

if __name__ == "__main__":
    main()
