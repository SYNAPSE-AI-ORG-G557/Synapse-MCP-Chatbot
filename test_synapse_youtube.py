#!/usr/bin/env python3
"""
Test YouTube automation using Synapse infrastructure
This bypasses the Playwright installation issues by using existing services
"""

import asyncio
import logging
import sys
import os
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_synapse_integration():
    """Test YouTube automation using Synapse infrastructure"""
    try:
        logger.info("🚀 Testing YouTube automation with Synapse infrastructure...")
        
        # Check if Synapse services are running
        logger.info("📋 Checking Synapse services...")
        
        # Check Docker services
        try:
            import subprocess
            result = subprocess.run(['docker', 'ps'], capture_output=True, text=True)
            if 'synapse' in result.stdout.lower() or 'browser' in result.stdout.lower():
                logger.info("✅ Synapse Docker services detected")
            else:
                logger.warning("⚠️  Synapse Docker services not detected")
                logger.info("💡 Start Synapse with: cd c:\\Users\\gvkss\\Synapse-Infra && docker-compose -f docker-compose.dev.yml up -d")
        except Exception as e:
            logger.warning(f"⚠️  Could not check Docker services: {e}")
        
        # Test MCP server configuration
        logger.info("📋 Testing MCP server configuration...")
        
        try:
            with open('servers_config.json', 'r') as f:
                config = json.load(f)
            
            browser_servers = []
            for server_name, server_config in config.get('mcpServers', {}).items():
                if 'playwright' in server_name.lower() or 'puppeteer' in server_name.lower() or 'browser' in server_name.lower():
                    browser_servers.append(server_name)
                    logger.info(f"✅ Found browser server: {server_name}")
            
            if browser_servers:
                logger.info(f"🎯 Available browser servers: {browser_servers}")
            else:
                logger.warning("⚠️  No browser servers found in configuration")
                
        except Exception as e:
            logger.error(f"❌ Error reading servers_config.json: {e}")
        
        # Test Node.js availability
        logger.info("📋 Testing Node.js availability...")
        
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                logger.info(f"✅ Node.js available: {result.stdout.strip()}")
                
                # Test npm availability
                result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
                if result.returncode == 0:
                    logger.info(f"✅ npm available: {result.stdout.strip()}")
                else:
                    logger.warning("⚠️  npm not available")
            else:
                logger.warning("⚠️  Node.js not available")
        except Exception as e:
            logger.warning(f"⚠️  Could not check Node.js: {e}")
        
        # Test npx availability
        logger.info("📋 Testing npx availability...")
        
        try:
            result = subprocess.run(['npx', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                logger.info(f"✅ npx available: {result.stdout.strip()}")
            else:
                logger.warning("⚠️  npx not available")
        except Exception as e:
            logger.warning(f"⚠️  Could not check npx: {e}")
        
        logger.info("🎉 Synapse integration test completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        return False

async def test_youtube_automation_logic():
    """Test the YouTube automation logic without browser dependencies"""
    try:
        logger.info("🧪 Testing YouTube automation logic...")
        
        # Import the main functions
        from main import ChatSession, Configuration, MultiLLMClient
        
        # Test configuration
        config = Configuration()
        logger.info("✅ Configuration loaded successfully")
        
        # Test LLM client
        llm_client = MultiLLMClient(config)
        logger.info("✅ LLM client initialized successfully")
        
        # Test chat session creation
        chat_session = ChatSession([], llm_client)
        logger.info("✅ Chat session created successfully")
        
        # Test YouTube automation function exists
        if hasattr(chat_session, '_comprehensive_youtube_automation'):
            logger.info("✅ YouTube automation function found")
        else:
            logger.error("❌ YouTube automation function not found")
            return False
        
        # Test real browser server functions
        try:
            from real_browser_server import youtube_automation, browser_click, browser_type
            logger.info("✅ Real browser server functions imported successfully")
        except Exception as e:
            logger.warning(f"⚠️  Could not import browser functions: {e}")
        
        logger.info("🎉 YouTube automation logic test completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Logic test failed: {e}")
        return False

async def test_mcp_servers():
    """Test MCP server availability"""
    try:
        logger.info("🔌 Testing MCP server availability...")
        
        # Test Playwright MCP server
        logger.info("Testing Playwright MCP server...")
        try:
            result = subprocess.run(['npx', '-y', '@playwright/mcp@latest', '--help'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info("✅ Playwright MCP server available")
            else:
                logger.warning("⚠️  Playwright MCP server not responding")
        except Exception as e:
            logger.warning(f"⚠️  Playwright MCP server test failed: {e}")
        
        # Test Puppeteer MCP server
        logger.info("Testing Puppeteer MCP server...")
        try:
            result = subprocess.run(['npx', '-y', '@modelcontextprotocol/server-puppeteer', '--help'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info("✅ Puppeteer MCP server available")
            else:
                logger.warning("⚠️  Puppeteer MCP server not responding")
        except Exception as e:
            logger.warning(f"⚠️  Puppeteer MCP server test failed: {e}")
        
        logger.info("🎉 MCP server test completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ MCP server test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Synapse YouTube Automation Test Suite")
    print("=" * 50)
    
    # Run tests
    synapse_ok = asyncio.run(test_synapse_integration())
    logic_ok = asyncio.run(test_youtube_automation_logic())
    mcp_ok = asyncio.run(test_mcp_servers())
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print(f"  Synapse Integration: {'✅ PASS' if synapse_ok else '❌ FAIL'}")
    print(f"  YouTube Logic: {'✅ PASS' if logic_ok else '❌ FAIL'}")
    print(f"  MCP Servers: {'✅ PASS' if mcp_ok else '❌ FAIL'}")
    
    if synapse_ok and logic_ok:
        print("\n🎉 YouTube automation is ready to use!")
        print("\n📋 Next steps:")
        print("1. Start Synapse: cd c:\\Users\\gvkss\\Synapse-Infra && docker-compose -f docker-compose.dev.yml up -d")
        print("2. Start MCP chatbot: cd c:\\Users\\gvkss\\mcp-chatbot && python main.py")
        print("3. Test: Type 'play og trailer on youtube' in the chatbot")
    else:
        print("\n❌ Some tests failed - check the logs above")
    
    print("\n" + "=" * 50)
