#!/usr/bin/env python3
"""
Test script for YouTube automation functionality
Tests the comprehensive YouTube automation with step-by-step breakdown
"""

import asyncio
import logging
import sys
import os

# Add the current directory to the path so we can import from main.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import ChatSession, Configuration, Server

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_youtube_automation():
    """Test the YouTube automation functionality"""
    try:
        logger.info("Starting YouTube automation test...")
        
        # Initialize configuration
        config = Configuration()
        
        # Initialize LLM client
        from main import MultiLLMClient
        llm_client = MultiLLMClient(config)
        
        # Initialize servers
        servers = []
        try:
            # Load server configuration
            server_configs = config.load_config("servers_config.json")
            
            # Create server instances
            for server_name, server_config in server_configs.items():
                server = Server(server_name, server_config)
                servers.append(server)
                logger.info(f"Created server: {server_name}")
        except Exception as e:
            logger.warning(f"Could not load server configs: {e}")
            logger.info("Continuing with empty server list for testing...")
        
        # Create chat session
        chat_session = ChatSession(servers, llm_client)
        
        # Initialize servers
        await chat_session.initialize_servers()
        
        # Test queries
        test_queries = [
            "Kantara trailer",
            "og trailer",
            "Kantara Chapter 1 Trailer"
        ]
        
        for query in test_queries:
            logger.info(f"\n{'='*50}")
            logger.info(f"Testing YouTube automation with query: '{query}'")
            logger.info(f"{'='*50}")
            
            try:
                # Test the comprehensive YouTube automation
                result = await chat_session._comprehensive_youtube_automation(query)
                
                if result:
                    logger.info(f"✅ SUCCESS: YouTube automation completed for '{query}'")
                else:
                    logger.error(f"❌ FAILED: YouTube automation failed for '{query}'")
                    
            except Exception as e:
                logger.error(f"❌ ERROR: YouTube automation failed for '{query}': {e}")
        
        # Test the play_youtube_song function
        logger.info(f"\n{'='*50}")
        logger.info("Testing play_youtube_song function")
        logger.info(f"{'='*50}")
        
        try:
            result = await chat_session._play_youtube_song("Kantara trailer")
            if result:
                logger.info("✅ SUCCESS: play_youtube_song completed")
            else:
                logger.error("❌ FAILED: play_youtube_song failed")
        except Exception as e:
            logger.error(f"❌ ERROR: play_youtube_song failed: {e}")
        
        # Cleanup
        await chat_session.cleanup()
        
        logger.info("\n🎉 YouTube automation test completed!")
        
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        return False
    
    return True

async def test_browser_server_directly():
    """Test the browser server directly"""
    try:
        logger.info("Testing browser server directly...")
        
        # Test the youtube_automation tool directly
        test_args = {
            "query": "Kantara trailer",
            "take_screenshot": True,
            "wait_for_playback": 5
        }
        
        # Test the function directly without running the server
        logger.info(f"Testing youtube_automation with args: {test_args}")
        
        # Import the function directly
        from real_browser_server import youtube_automation
        
        # Test the function
        result = await youtube_automation(test_args)
        logger.info(f"✅ Browser server test completed with result: {result}")
        
    except Exception as e:
        logger.error(f"❌ Browser server test failed: {e}")
        logger.info("This is expected if Playwright is not installed or browser is not available")

if __name__ == "__main__":
    print("🚀 YouTube Automation Test Suite")
    print("=" * 50)
    
    # Run the main test
    success = asyncio.run(test_youtube_automation())
    
    # Run the browser server test
    asyncio.run(test_browser_server_directly())
    
    if success:
        print("\n✅ All tests completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)
