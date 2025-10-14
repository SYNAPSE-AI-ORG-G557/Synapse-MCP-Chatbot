#!/usr/bin/env python3
"""
Test script to verify Docker to host connection
"""
import requests
import json

def test_connection():
    print("🧪 Testing Docker to Host Connection...")
    print("=" * 50)
    
    # Test 1: MCP API Server (port 8016)
    print("1️⃣ Testing MCP API Server on port 8016...")
    try:
        response = requests.get("http://localhost:8016/health", timeout=5)
        print(f"   ✅ MCP API Server: Status {response.status_code}")
        print(f"   📝 Response: {response.json()}")
    except Exception as e:
        print(f"   ❌ MCP API Server: {e}")
    
    # Test 2: Synapse Bridge (port 8015)
    print("\n2️⃣ Testing Synapse Bridge on port 8015...")
    try:
        response = requests.get("http://localhost:8015/health", timeout=5)
        print(f"   ✅ Synapse Bridge: Status {response.status_code}")
        print(f"   📝 Response: {response.json()}")
    except Exception as e:
        print(f"   ❌ Synapse Bridge: {e}")
    
    # Test 3: Browser Automation
    print("\n3️⃣ Testing Browser Automation...")
    try:
        payload = {
            "user_request": "open youtube",
            "user_id": "test_user",
            "conversation_id": "test_conv",
            "automation_type": "browser"
        }
        response = requests.post("http://localhost:8015/automation/real-browser", json=payload, timeout=10)
        print(f"   ✅ Browser Automation: Status {response.status_code}")
        result = response.json()
        print(f"   📝 Action: {result.get('result', {}).get('action', 'unknown')}")
        print(f"   📝 Message: {result.get('result', {}).get('message', 'no message')[:100]}...")
    except Exception as e:
        print(f"   ❌ Browser Automation: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Connection test completed!")

if __name__ == "__main__":
    test_connection()
