#!/usr/bin/env python3
"""
Test script to verify dashboard data flow
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:5000"

def test_endpoints():
    """Test all dashboard endpoints"""
    print("=" * 60)
    print("DASHBOARD API TEST")
    print("=" * 60)
    
    # Test 1: Status
    print("\n1️⃣  Testing /api/status...")
    try:
        response = requests.get(f"{BASE_URL}/api/status")
        print(f"   Status: {response.status_code}")
        print(f"   Data: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Start bot
    print("\n2️⃣  Testing /api/start (POST)...")
    try:
        response = requests.post(f"{BASE_URL}/api/start")
        print(f"   Status: {response.status_code}")
        print(f"   Data: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Wait for analysis
    print("\n⏳ Waiting 15 seconds for analysis...")
    time.sleep(15)
    
    # Test 3: Chart data
    print("\n3️⃣  Testing /api/chart...")
    try:
        response = requests.get(f"{BASE_URL}/api/chart")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Chart data received:")
            print(f"      - Candles: {len(data.get('timestamp', []))}")
            print(f"      - Has Tenkan: {'tenkan' in data}")
            print(f"      - Has Kijun: {'kijun' in data}")
            print(f"      - Has Volume: {'volume' in data}")
            print(f"      - Sample close: {data.get('close', ['N/A'])[0]}")
        else:
            print(f"   ❌ Error: {response.json()}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 4: Analysis
    print("\n4️⃣  Testing /api/analysis...")
    try:
        response = requests.get(f"{BASE_URL}/api/analysis")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Analysis received:")
            print(f"      - Price: {data.get('price')}")
            print(f"      - Signal: {data.get('ichimoku_signal', {}).get('signal')}")
            print(f"      - Strength: {data.get('ichimoku_signal', {}).get('strength')}%")
        else:
            print(f"   ❌ Error: {response.json()}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 5: Status after running
    print("\n5️⃣  Testing /api/status (after start)...")
    try:
        response = requests.get(f"{BASE_URL}/api/status")
        data = response.json()
        print(f"   Status: {response.status_code}")
        print(f"   Running: {data.get('running')}")
        print(f"   Uptime: {data.get('uptime')}")
        print(f"   Current Price: {data.get('current_price')}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 6: Stop bot
    print("\n6️⃣  Testing /api/stop (POST)...")
    try:
        response = requests.post(f"{BASE_URL}/api/stop")
        print(f"   Status: {response.status_code}")
        print(f"   Data: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    print("\n🚀 Make sure dashboard is running: python dashboard.py\n")
    test_endpoints()
