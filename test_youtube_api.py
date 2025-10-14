#!/usr/bin/env python3
"""
Test YouTube automation via the MCP API server
"""

import requests
import json
import time

def test_youtube_automation():
    """Test YouTube automation through the API"""
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    time.sleep(5)
    
    # Test health endpoint
    try:
        response = requests.get("http://localhost:8001/health", timeout=10)
        if response.status_code == 200:
            print("✅ Server is healthy")
            print(f"Health status: {response.json()}")
        else:
            print(f"❌ Server health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Could not connect to server: {e}")
        return False
    
    # Test YouTube automation
    test_queries = [
        "open youtube and play og trailer",
        "play Kantara trailer on youtube",
        "youtube kantara chapter 1 trailer"
    ]
    
    for query in test_queries:
        print(f"\n🎬 Testing: '{query}'")
        
        try:
            response = requests.post(
                "http://localhost:8001/query",
                json={
                    "query": query,
                    "user_id": "test_user"
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Response: {result['response']}")
                print(f"Success: {result['success']}")
            else:
                print(f"❌ Request failed: {response.status_code}")
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"❌ Request error: {e}")
    
    # Test direct YouTube automation endpoint
    print(f"\n🎯 Testing direct YouTube automation endpoint")
    try:
        response = requests.post(
            "http://localhost:8001/youtube-automation",
            json={
                "query": "og trailer",
                "user_id": "test_user"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Direct automation response: {result['response']}")
            print(f"Success: {result['success']}")
        else:
            print(f"❌ Direct automation failed: {response.status_code}")
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Direct automation error: {e}")
    
    return True

if __name__ == "__main__":
    print("🚀 Testing YouTube Automation via MCP API Server")
    print("=" * 50)
    
    success = test_youtube_automation()
    
    if success:
        print("\n🎉 YouTube automation test completed!")
    else:
        print("\n❌ YouTube automation test failed!")
    
    print("\n" + "=" * 50)
