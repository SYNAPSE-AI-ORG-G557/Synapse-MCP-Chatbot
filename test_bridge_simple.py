#!/usr/bin/env python3
"""
Simple test for the MCP bridge service
"""
import asyncio
import httpx
import json

async def test_bridge():
    """Test the bridge service"""
    try:
        # Test health endpoint
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8015/health")
            print(f"Health check: {response.status_code}")
            print(f"Response: {response.text}")
            
            # Test root endpoint
            response = await client.get("http://localhost:8015/")
            print(f"Root endpoint: {response.status_code}")
            print(f"Response: {response.text}")
            
            # Test automation endpoint
            payload = {
                "user_request": "open youtube and search for music",
                "user_id": "test_user",
                "conversation_id": "test_conv",
                "automation_type": "browser"
            }
            
            response = await client.post("http://localhost:8015/automation/real-browser", json=payload)
            print(f"Automation test: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_bridge())
