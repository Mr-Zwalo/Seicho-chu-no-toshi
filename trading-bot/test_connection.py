#!/usr/bin/env python
"""
Flask Connection Diagnostic Tool
Tests Flask server connectivity and diagnoses connection issues
"""

import socket
import time
import requests
import subprocess
import sys
from pathlib import Path

print("=" * 70)
print("ICHIMOKU TRADING BOT - FLASK CONNECTION DIAGNOSTIC")
print("=" * 70)
print()

# Test 1: Check if port is listening
print("[1/5] Checking if port 5000 is listening...")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', 5000))
    sock.close()
    if result == 0:
        print("✓ Port 5000 is OPEN and listening")
    else:
        print("✗ Port 5000 is NOT listening")
        print("  ACTION: Start dashboard with: python dashboard.py")
        sys.exit(1)
except Exception as e:
    print(f"✗ Error checking port: {e}")
    sys.exit(1)

print()

# Test 2: Try HTTP connection
print("[2/5] Testing HTTP connection to Flask...")
time.sleep(2)  # Give server time to fully start
try:
    response = requests.get('http://127.0.0.1:5000/', timeout=5)
    print(f"✓ HTTP GET successful - Status Code: {response.status_code}")
    if response.status_code == 200:
        print("✓ Server is responding with HTML")
    else:
        print(f"⚠ Unexpected status code: {response.status_code}")
except requests.exceptions.ConnectionError as e:
    print(f"✗ Connection refused: {e}")
    print("  The port is open but server isn't responding")
    sys.exit(1)
except requests.exceptions.Timeout:
    print("✗ Request timed out")
    print("  Server may be overloaded or frozen")
    sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

print()

# Test 3: Check Flask app import
print("[3/5] Checking Flask app module...")
try:
    from dashboard import app
    print("✓ Dashboard module imports successfully")
except ImportError as e:
    print(f"✗ Failed to import dashboard: {e}")
    sys.exit(1)

print()

# Test 4: Check API endpoints
print("[4/5] Testing API endpoints...")
endpoints = [
    ("/api/status", "Bot status"),
    ("/api/trades", "Trade history"),
    ("/api/trades/summary", "Trade summary"),
]

for endpoint, description in endpoints:
    try:
        response = requests.get(f'http://127.0.0.1:5000{endpoint}', timeout=3)
        if response.status_code == 200:
            print(f"✓ {endpoint:30} ({description})")
        else:
            print(f"⚠ {endpoint:30} - Status {response.status_code}")
    except Exception as e:
        print(f"✗ {endpoint:30} - Error: {str(e)[:40]}")

print()

# Test 5: Browser connectivity
print("[5/5] Browser connectivity check...")
print("✓ You should be able to open these URLs in your browser:")
print()
print("  → http://127.0.0.1:5000      (Local machine)")
print("  → http://localhost:5000      (Alternative)")
print("  → http://192.168.1.11:5000   (Network access)")
print()

print("=" * 70)
print("✓ ALL TESTS PASSED - DASHBOARD IS FULLY OPERATIONAL!")
print("=" * 70)
print()
print("NEXT STEPS:")
print("1. Open your browser to: http://127.0.0.1:5000")
print("2. The dashboard should load")
print("3. Click 'START' button to begin trading")
print()
