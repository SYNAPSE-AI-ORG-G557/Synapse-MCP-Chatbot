#!/usr/bin/env python3
"""
Test YouTube automation integration
"""
import asyncio
import httpx
import json

async def test_youtube_automation():
    """Test YouTube automation through the bridge"""
    try:
        async with httpx.AsyncClient() as client:
            # Test YouTube automation
            payload = {
                "user_request": "open youtube and search for kantara trailer",
                "user_id": "test_user",
                "conversation_id": "test_conv",
                "automation_type": "browser"
            }
            
            print("Testing YouTube automation...")
            response = await client.post("http://localhost:8015/automation/real-browser", json=payload)
            print(f"Response status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    print("✅ YouTube automation test PASSED!")
                    return True
                else:
                    print("❌ YouTube automation test FAILED!")
                    return False
            else:
                print("❌ HTTP request failed!")
                return False
                
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_youtube_automation())
    if success:
        print("\n🎉 All tests passed! Browser automation is working!")
    else:
        print("\n💥 Tests failed!")
